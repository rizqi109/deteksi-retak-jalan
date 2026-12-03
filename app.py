"""Aplikasi deteksi retak permukaan (tahap 1: upload foto -> mask -> luas %)."""

import cv2
import numpy as np
import streamlit as st
from PIL import Image, ImageOps
from ultralytics import YOLO

# --- Konstanta (samakan dengan evaluasi Adrian) ---
MODEL_SEG = "models/best_seg.pt"
CONF = 0.25


# --- Hitung luas retak (fungsi yang sama dengan notebook Adrian) ---
def area_pct(polygons, h, w):
    mask = np.zeros((h, w), np.uint8)
    for poly in polygons:
        if len(poly) >= 3:
            cv2.fillPoly(mask, [np.round(poly).astype(np.int32)], 1)
    return 100 * mask.mean()


# --- Muat model sekali saja, lalu disimpan di cache ---
@st.cache_resource
def muat_model(path):
    return YOLO(path)


# --- Tampilan ---
st.set_page_config(page_title="Deteksi Retak", layout="wide")
st.title("Deteksi dan Luas Retak Permukaan")

model = muat_model(MODEL_SEG)
file_foto = st.file_uploader("Upload foto", type=["jpg", "jpeg", "png"])

if file_foto is not None:
    # Baca foto, putar sesuai EXIF (foto HP sering tersimpan miring), ubah ke RGB
    foto = ImageOps.exif_transpose(Image.open(file_foto)).convert("RGB")
    # Ultralytics menganggap array numpy berformat BGR (gaya OpenCV)
    foto_bgr = cv2.cvtColor(np.array(foto), cv2.COLOR_RGB2BGR)

    # Jalankan segmentasi
    hasil = model.predict(foto_bgr, conf=CONF, verbose=False)[0]
    h, w = hasil.orig_shape
    poligon = hasil.masks.xy if hasil.masks is not None else []
    luas = area_pct(poligon, h, w)

    # Gambar hasil (mask + kotak) dari Ultralytics berformat BGR -> ubah ke RGB
    gambar_hasil = cv2.cvtColor(hasil.plot(), cv2.COLOR_BGR2RGB)

    kiri, kanan = st.columns(2)
    kiri.image(foto, caption="Foto asli", width="stretch")
    kanan.image(gambar_hasil, caption="Hasil segmentasi", width="stretch")

    c1, c2 = st.columns(2)
    c1.metric("Luas retak (% area gambar)", f"{luas:.2f}%")
    c2.metric("Jumlah area retak terdeteksi", len(poligon))

    if len(poligon) == 0:
        st.info("Tidak ada retak terdeteksi pada foto ini.")
