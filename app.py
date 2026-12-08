"""Aplikasi deteksi retak permukaan: foto -> mask -> luas % -> prioritas -> GPS -> peta."""

import io
from pathlib import Path

import cv2
import numpy as np
import streamlit as st
from PIL import Image, ImageOps, UnidentifiedImageError
from streamlit_folium import st_folium
from ultralytics import YOLO

from src.exif_utils import baca_gps
from src.peta import buat_peta

# --- Konstanta (samakan dengan evaluasi Adrian) ---
# Path dihitung dari lokasi app.py, jadi aplikasi tetap jalan dari folder mana pun
MODEL_SEG = str(Path(__file__).parent / "models" / "best_seg.pt")
MODEL_DET = str(Path(__file__).parent / "models" / "best_det.pt")
CONF = 0.25

# Batas prioritas (% luas retak), FINAL dari Adrian: persentil 33,33 dan 66,67
# luas label di 3.717 gambar train (notebooks/Ambang Prioritas.ipynb, README).
# Aturan buatan tim, bukan standar teknik sipil.
BATAS_RENDAH = 1.383  # luas < 1,383%                 -> rendah
BATAS_TINGGI = 2.335  # 1,383% sampai < 2,335% -> sedang ; >= 2,335% -> tinggi

LEBAR_TAMPIL = 1280   # foto HP diperkecil hanya untuk ditampilkan (luas tetap dari resolusi asli)


# --- Hitung luas retak (fungsi yang sama dengan notebook Adrian) ---
def area_pct(polygons, h, w):
    mask = np.zeros((h, w), np.uint8)
    for poly in polygons:
        if len(poly) >= 3:
            cv2.fillPoly(mask, [np.round(poly).astype(np.int32)], 1)
    return 100 * mask.mean()


# --- Tentukan prioritas dari luas ---
def tentukan_prioritas(luas):
    # Dibandingkan dengan luas asli (tidak dibulatkan), sama seperti cara Adrian
    # menguji ambang di README, supaya hasil aplikasi = hasil evaluasi.
    if luas == 0:
        return None         # tidak ada retak terdeteksi
    if luas < BATAS_RENDAH:
        return "rendah"
    if luas < BATAS_TINGGI:
        return "sedang"
    return "tinggi"


def kotak_ke_poligon(xyxy):
    """Ubah kotak [x1, y1, x2, y2] menjadi poligon 4 titik, supaya bisa dihitung area_pct."""
    x1, y1, x2, y2 = xyxy
    return np.array([[x1, y1], [x2, y1], [x2, y2], [x1, y2]])


def baca_foto(data):
    """Bytes file -> array RGB, sudah diputar sesuai EXIF (foto HP sering tersimpan miring)."""
    return np.array(ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB"))


def perkecil(gambar):
    """Perkecil gambar (array RGB) agar ringan ditampilkan."""
    h, w = gambar.shape[:2]
    if w <= LEBAR_TAMPIL:
        return gambar
    skala = LEBAR_TAMPIL / w
    return cv2.resize(gambar, (LEBAR_TAMPIL, round(h * skala)), interpolation=cv2.INTER_AREA)


# --- Muat model sekali saja, lalu disimpan di cache ---
@st.cache_resource
def muat_model(path):
    return YOLO(path)


# --- Analisis satu foto; hasil di-cache per isi file ---
# Streamlit menjalankan ulang seluruh skrip setiap ada interaksi (misal klik peta).
# Dengan cache, foto yang sama tidak diproses model berulang kali.
@st.cache_data(show_spinner=False, max_entries=30)
def analisis(data):
    foto_rgb = baca_foto(data)
    foto_bgr = cv2.cvtColor(foto_rgb, cv2.COLOR_RGB2BGR)   # Ultralytics menganggap array = BGR

    hasil = muat_model(MODEL_SEG).predict(foto_bgr, conf=CONF, verbose=False)[0]
    h, w = hasil.orig_shape
    poligon = hasil.masks.xy if hasil.masks is not None else []
    luas = area_pct(poligon, h, w)
    gambar_hasil = cv2.cvtColor(hasil.plot(), cv2.COLOR_BGR2RGB)

    return {
        "foto": perkecil(foto_rgb),
        "hasil": perkecil(gambar_hasil),
        "luas": luas,
        "jumlah": len(poligon),
        "gps": baca_gps(io.BytesIO(data)),   # (lintang, bujur, waktu) atau None
    }


# --- Deteksi (kotak) untuk mode Bandingkan; luas = luas gabungan semua kotak ---
@st.cache_data(show_spinner=False, max_entries=30)
def analisis_deteksi(data):
    foto_bgr = cv2.cvtColor(baca_foto(data), cv2.COLOR_RGB2BGR)
    hasil = muat_model(MODEL_DET).predict(foto_bgr, conf=CONF, verbose=False)[0]
    h, w = hasil.orig_shape
    kotak = [kotak_ke_poligon(b) for b in hasil.boxes.xyxy.cpu().numpy()]
    return {
        "hasil": perkecil(cv2.cvtColor(hasil.plot(), cv2.COLOR_BGR2RGB)),
        "luas": area_pct(kotak, h, w),
        "jumlah": len(kotak),
    }


# --- Tampilan ---
st.set_page_config(page_title="Deteksi Retak", layout="wide")
st.title("Deteksi dan Pemetaan Retak Permukaan")
st.caption(
    f"Prioritas: rendah < {BATAS_RENDAH}% · sedang {BATAS_RENDAH}% sampai < {BATAS_TINGGI}% · "
    f"tinggi ≥ {BATAS_TINGGI}% luas gambar (dari sebaran data train). "
    "Aturan tim, bukan standar teknik sipil."
)

muat_model(MODEL_SEG)
daftar_file = st.file_uploader(
    "Upload foto (boleh lebih dari satu)", type=["jpg", "jpeg", "png"], accept_multiple_files=True
)
mode = st.radio(
    "Mode", ["Analisis dan peta", "Bandingkan deteksi vs segmentasi"], horizontal=True
)

titik_peta = []   # titik untuk peta: hanya foto yang punya GPS dan ada retaknya

for file_foto in daftar_file:
    st.divider()
    st.subheader(file_foto.name)

    try:
        with st.spinner("Menganalisis foto..."):
            r = analisis(file_foto.getvalue())
            if mode != "Analisis dan peta":
                d = analisis_deteksi(file_foto.getvalue())
    except UnidentifiedImageError:
        st.error("File ini bukan gambar yang bisa dibaca. Coba upload foto JPG atau PNG.")
        continue

    # --- Mode Bandingkan: kiri kotak deteksi, kanan mask segmentasi ---
    if mode != "Analisis dan peta":
        kiri, kanan = st.columns(2)
        kiri.image(d["hasil"], caption="Deteksi (best_det.pt): kotak", width="stretch")
        kiri.metric("Luas versi kotak (% area gambar)", f"{d['luas']:.2f}%")
        kiri.caption(f"{d['jumlah']} kotak terdeteksi")
        kanan.image(r["hasil"], caption="Segmentasi (best_seg.pt): mask", width="stretch")
        kanan.metric("Luas versi mask (% area gambar)", f"{r['luas']:.2f}%")
        kanan.caption(f"{r['jumlah']} area retak terdeteksi")

        if r["luas"] > 0 and d["luas"] > 0:
            st.info(
                f"Luas versi kotak **{d['luas'] / r['luas']:.1f}×** luas versi mask. "
                "Kotak ikut menghitung permukaan mulus di sekitar retak, "
                "jadi segmentasi dipakai untuk menghitung luas."
            )
        elif r["luas"] == 0 and d["luas"] == 0:
            st.info("Kedua model tidak menemukan retak pada foto ini.")
        else:
            st.info("Hanya salah satu model yang menemukan retak pada foto ini.")
        continue

    prioritas = tentukan_prioritas(r["luas"])

    kiri, kanan = st.columns(2)
    kiri.image(r["foto"], caption="Foto asli", width="stretch")
    kanan.image(r["hasil"], caption="Hasil segmentasi", width="stretch")

    c1, c2, c3 = st.columns(3)
    c1.metric("Luas retak (% area gambar)", f"{r['luas']:.2f}%")
    c2.metric("Prioritas", prioritas.capitalize() if prioritas else "-")
    c3.metric("Jumlah area retak", r["jumlah"])

    if prioritas is None:
        st.info("Tidak ada retak terdeteksi pada foto ini (model tidak menemukan retak).")

    if r["gps"] is None:
        st.warning("Foto ini tidak punya data GPS, jadi tidak ditampilkan di peta.")
    else:
        lintang, bujur, waktu = r["gps"]
        st.write(f"📍 Lokasi: {lintang:.6f}, {bujur:.6f}" + (f" · diambil {waktu}" if waktu else ""))
        if prioritas is not None:
            titik_peta.append({
                "nama_file": file_foto.name,
                "lintang": lintang,
                "bujur": bujur,
                "luas": r["luas"],
                "prioritas": prioritas,
            })

# --- Peta semua titik retak (hanya di mode Analisis) ---
if daftar_file and mode == "Analisis dan peta":
    st.divider()
    st.subheader("Peta lokasi retak")
    if titik_peta:
        st.caption("Hijau = rendah, kuning = sedang, merah = tinggi. Klik titik untuk detail.")
        # returned_objects=[]: klik/geser peta tidak memicu analisis ulang
        st_folium(buat_peta(titik_peta), height=450, use_container_width=True, returned_objects=[])
    else:
        st.info("Belum ada foto retak yang punya data GPS untuk ditampilkan di peta.")
