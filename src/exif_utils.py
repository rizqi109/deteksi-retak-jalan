# Fungsi untuk membaca metadata GPS dari foto
import math
from datetime import datetime

from PIL import Image
from PIL.ExifTags import GPSTAGS

# Nomor tag EXIF yang dipakai
IFD_EXIF = 0x8769           # bagian "Exif" (tempat DateTimeOriginal di foto HP/kamera)
IFD_GPS = 0x8825            # bagian "GPS"
TAG_DATETIME_ORIGINAL = 36867
TAG_DATETIME = 306          # cadangan: waktu file terakhir diubah (di IFD utama)


def _baca_waktu(exif):
    """Ambil waktu foto diambil, format "YYYY-MM-DD HH:MM". None jika tidak ada."""
    teks = exif.get_ifd(IFD_EXIF).get(TAG_DATETIME_ORIGINAL) or exif.get(TAG_DATETIME)
    if not teks:
        return None
    try:
        # Format asli EXIF: "2026:12:02 14:30:05"
        waktu = datetime.strptime(str(teks).strip("\x00 "), "%Y:%m:%d %H:%M:%S")
        return waktu.strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return None


def _konversi_dms_ke_desimal(dms, ref):
    """
    Mengubah koordinat GPS DMS menjadi decimal degrees.
    DMS = Degrees, Minutes, Seconds.
    """
    derajat = float(dms[0])
    menit = float(dms[1])
    detik = float(dms[2])

    koordinat = derajat + (menit / 60) + (detik / 3600)

    if ref in ("S", "W"):
        koordinat *= -1

    return koordinat


def baca_gps(file_foto):
    """
    Membaca GPS dan waktu pengambilan foto dari metadata EXIF.

    Parameter:
        file_foto: path foto atau file foto (file-like object).

    Return:
        (lintang, bujur, waktu) jika GPS tersedia.
        lintang/bujur desimal (selatan dan barat bernilai negatif),
        waktu string "YYYY-MM-DD HH:MM" atau None jika tidak tercatat.
        None jika GPS tidak tersedia atau metadata gagal dibaca.
    """
    # Catat posisi baca file supaya bisa dikembalikan; kalau tidak,
    # pembacaan foto berikutnya (misal oleh model) mulai dari tengah file.
    posisi_awal = file_foto.tell() if hasattr(file_foto, "seek") else None

    try:
        with Image.open(file_foto) as img:
            exif = img.getexif()

            if not exif:
                return None

            gps_data = exif.get_ifd(IFD_GPS)

            if not gps_data:
                return None

            gps = {
                GPSTAGS.get(tag, tag): value
                for tag, value in gps_data.items()
            }

            latitude = gps.get("GPSLatitude")
            latitude_ref = gps.get("GPSLatitudeRef")

            longitude = gps.get("GPSLongitude")
            longitude_ref = gps.get("GPSLongitudeRef")

            if not all([
                latitude,
                latitude_ref,
                longitude,
                longitude_ref
            ]):
                return None

            lat = _konversi_dms_ke_desimal(
                latitude, latitude_ref
            )

            lon = _konversi_dms_ke_desimal(
                longitude, longitude_ref
            )

            # Nilai rusak (pembagi 0 -> NaN) atau 0,0 (HP belum dapat sinyal GPS)
            # dianggap tidak punya GPS
            if not (math.isfinite(lat) and math.isfinite(lon)):
                return None
            if lat == 0 and lon == 0:
                return None

            return (lat, lon, _baca_waktu(exif))

    except Exception:
        return None

    finally:
        if posisi_awal is not None:
            file_foto.seek(posisi_awal)
