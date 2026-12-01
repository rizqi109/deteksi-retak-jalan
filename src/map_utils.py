
import folium


def buat_peta(daftar_titik):
    """
    Membuat peta lokasi retak berdasarkan koordinat GPS.

    Parameter:
        daftar_titik: list dictionary berisi latitude,
        longitude, dan prioritas.

    Return:
        Objek peta Folium.
    """

    warna_prioritas = {
        "rendah": "green",
        " "sedang": "yellow",
        "tinggi": "red"
    }

    # Jika data lokasi kosong
    if not daftar_titik:
        return folium.Map(
            location=[-2.5, 118.0],
            zoom_start=5
        )

    # Menghitung pusat peta
    pusat_lat = sum(
        titik["latitude"] for titik in daftar_titik
    ) / len(daftar_titik)

    pusat_lon = sum(
        titik["longitude"] for titik in daftar_titik
    ) / len(daftar_titik)

    # Membuat peta
    peta = folium.Map(
        location=[pusat_lat, pusat_lon],
        zoom_start=15
    )

    # Membuat marker untuk setiap lokasi retak
    for titik in daftar_titik:

        lat = titik["latitude"]
        lon = titik["longitude"]
        prioritas = str(
            titik.get("prioritas", "rendah")
        ).lower()

        warna = warna_prioritas.get(
            prioritas, "blue"
        )

        popup = f"""
        <b>Lokasi Retak</b><br>
        Latitude: {lat}<br>
        Longitude: {lon}<br>
        Prioritas: {prioritas.capitalize()}
        """

        folium.CircleMarker(
            location=[lat, lon],
            radius=8,
            color=warna,
            fill=True,
            fill_color=warna,
            fill_opacity=0.8,
            popup=popup,
            tooltip=f"Prioritas {prioritas.capitalize()}"
        ).add_to(peta)

    return peta
