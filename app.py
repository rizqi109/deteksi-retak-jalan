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
CONF = 0.25

# Batas prioritas (% luas retak). SEMENTARA: dari data test (n=112).
# Ganti dengan angka final Adrian (dari data train) jika sudah ada.
# Aturan buatan tim, bukan standar teknik sipil.
BATAS_RENDAH = 1.25   # luas < 1,25%        -> rendah
BATAS_TINGGI = 2.33   # 1,25% - 2,33%       -> sedang ; > 2,33% -> tinggi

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
    luas = round(luas, 2)   # bandingkan angka yang sama dengan yang tampil di layar
    if luas == 0:
        return None         # tidak ada retak terdeteksi
    if luas < BATAS_RENDAH:
        return "rendah"
    if luas <= BATAS_TINGGI:
        return "sedang"
    return "tinggi"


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
    foto = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    foto_rgb = np.array(foto)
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


# --- Tampilan ---
st.set_page_config(page_title="Deteksi Retak", layout="wide")
st.title("Deteksi dan Pemetaan Retak Permukaan")
st.caption(
    f"Prioritas (sementara): rendah < {BATAS_RENDAH}% · sedang {BATAS_RENDAH}–{BATAS_TINGGI}% · "
    f"tinggi > {BATAS_TINGGI}% luas gambar. Aturan tim, bukan standar teknik sipil."
)

muat_model(MODEL_SEG)
daftar_file = st.file_uploader(
    "Upload foto (boleh lebih dari satu)", type=["jpg", "jpeg", "png"], accept_multiple_files=True
)

titik_peta = []   # titik untuk peta: hanya foto yang punya GPS dan ada retaknya

for file_foto in daftar_file:
    st.divider()
    st.subheader(file_foto.name)

    try:
        with st.spinner("Menganalisis foto..."):
            r = analisis(file_foto.getvalue())
    except UnidentifiedImageError:
        st.error("File ini bukan gambar yang bisa dibaca. Coba upload foto JPG atau PNG.")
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

# --- Peta semua titik retak ---
if daftar_file:
    st.divider()
    st.subheader("Peta lokasi retak")
    if titik_peta:
        st.caption("Hijau = rendah, kuning = sedang, merah = tinggi. Klik titik untuk detail.")
        # returned_objects=[]: klik/geser peta tidak memicu analisis ulang
        st_folium(buat_peta(titik_peta), height=450, use_container_width=True, returned_objects=[])
    else:
        st.info("Belum ada foto retak yang punya data GPS untuk ditampilkan di peta.")
