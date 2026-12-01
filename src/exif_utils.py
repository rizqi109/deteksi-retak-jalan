# Fungsi untuk membaca metadata GPS dari foto
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS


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
        (latitude, longitude, waktu) jika GPS tersedia.
        None jika GPS tidak tersedia atau metadata gagal dibaca.
    """
    try:
        with Image.open(file_foto) as img:
            exif = img.getexif()

            if not exif:
                return None

            gps_data = exif.get_ifd(34853)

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

            # Membaca waktu pengambilan foto
            waktu = None

            for tag_id, value in exif.items():
                nama_tag = TAGS.get(tag_id, tag_id)

                if nama_tag == "DateTimeOriginal":
                    waktu = str(value)
                    break

            return (lat, lon, waktu)

    except Exception:
        return None
