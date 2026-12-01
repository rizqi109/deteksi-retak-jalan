# Sistem Identifikasi dan Pemetaan Retak Permukaan Jalan

Proyek ini bertujuan untuk membangun sistem identifikasi dan pemetaan retak permukaan jalan menggunakan metode **Instance Segmentation YOLO** yang dilengkapi dengan metadata geolokasi foto. Sistem dikembangkan untuk membantu proses identifikasi kerusakan jalan serta menampilkan lokasi kerusakan berdasarkan koordinat GPS yang tersimpan pada foto.

## Deskripsi Proyek

Kerusakan permukaan jalan, khususnya retak, perlu diidentifikasi dan didokumentasikan agar kondisi jalan dapat dipantau dengan lebih mudah. Proyek ini mengembangkan sistem yang memanfaatkan teknologi computer vision untuk mendeteksi retak pada permukaan jalan.

Hasil identifikasi kemudian dapat dikaitkan dengan metadata geolokasi foto berupa latitude dan longitude. Informasi tersebut digunakan untuk menampilkan titik lokasi kerusakan pada peta sehingga hasil identifikasi tidak hanya berupa gambar, tetapi juga memiliki informasi lokasi.

## Tujuan

1. Mengidentifikasi retak pada permukaan jalan menggunakan Instance Segmentation YOLO.
2. Mengolah hasil identifikasi kerusakan berdasarkan gambar.
3. Membaca metadata GPS yang tersimpan pada foto.
4. Menampilkan lokasi retak jalan dalam bentuk peta digital.
5. Membantu dokumentasi dan pemetaan kondisi kerusakan jalan.

## Fitur Sistem

Fitur yang dikembangkan dalam proyek ini meliputi:

- **Identifikasi Retak Jalan:** Menggunakan model Instance Segmentation YOLO untuk mengenali area retak pada gambar.
- **Pembacaan Metadata GPS:** Mengambil informasi latitude, longitude, dan waktu pengambilan foto melalui metadata EXIF.
- **Pemetaan Lokasi:** Menampilkan titik lokasi kerusakan jalan menggunakan peta digital.
- **Visualisasi Prioritas Kerusakan:** Menggunakan penanda warna berdasarkan tingkat prioritas, yaitu hijau untuk rendah, kuning untuk sedang, dan merah untuk tinggi.

*Catatan: Fitur-fitur tersebut merupakan ruang lingkup pengembangan proyek dan akan disesuaikan dengan implementasi akhir aplikasi.*

## Teknologi yang Digunakan

- **Python** — Bahasa pemrograman utama.
- **YOLO Instance Segmentation** — Metode untuk mendeteksi dan memisahkan area retak pada gambar.
- **Pillow** — Membaca metadata EXIF pada foto.
- **Folium** — Membuat peta interaktif.
- **Streamlit dan streamlit-folium** — Mendukung penyajian aplikasi dan peta pada antarmuka web.
- **GitHub** — Pengelolaan kode sumber dan kolaborasi tim.

## Alur Kerja Sistem

1. Pengguna memasukkan gambar permukaan jalan.
2. Sistem melakukan identifikasi retak menggunakan model Instance Segmentation YOLO.
3. Sistem mengambil metadata GPS dari foto apabila tersedia.
4. Hasil identifikasi dan koordinat lokasi diolah menjadi informasi kerusakan.
5. Sistem menampilkan hasil identifikasi dan lokasi kerusakan pada peta.

## Struktur Folder

```text
deteksi-retak-jalan/
├── app.py
├── models/
│   └── README.md
├── src/
│   ├── exif_utils.py
│   └── map_utils.py
├── notebooks/
│   └── README.md
├── docs/
│   └── README.md
├── samples/
│   └── README.md
├── .gitignore
├── README.md
└── LICENSE
```

Keterangan:

- `app.py` — File utama aplikasi.
- `models/` — Tempat dokumentasi dan pengelolaan model.
- `src/` — Berisi fungsi pendukung sistem, termasuk pembacaan GPS dan pembuatan peta.
- `notebooks/` — Tempat notebook untuk eksperimen dan pengujian.
- `docs/` — Dokumentasi proyek.
- `samples/` — Tempat contoh data yang aman untuk dibagikan.
- `.gitignore` — Mengatur file dan folder yang tidak perlu dikirim ke GitHub.
- `LICENSE` — Informasi lisensi proyek.

## Instalasi dan Persiapan

Pastikan Python dan Git sudah terpasang pada komputer.

Clone repository:

```bash
git clone https://github.com/rizqi109/deteksi-retak-jalan.git
```

Masuk ke folder proyek:

```bash
cd deteksi-retak-jalan
```

Buat virtual environment:

```bash
python -m venv .venv
```

Aktifkan virtual environment pada Windows:

```bash
.venv\Scripts\activate
```

Setelah file `requirements.txt` tersedia, instal dependensi menggunakan:

```bash
pip install -r requirements.txt
```

## Dokumentasi dan Hasil

Dokumentasi proses pengembangan, pengujian, serta tangkapan layar hasil aplikasi akan ditambahkan pada folder `docs/` setelah implementasi dan pengujian sistem selesai.

## Tim Pengembang

Proyek ini dikerjakan secara berkelompok dengan pembagian tugas pada beberapa bagian pengembangan, antara lain:

- Pengembangan model identifikasi retak jalan.
- Pengolahan dan analisis hasil deteksi.
- Pengembangan aplikasi dan integrasi sistem.
- Pengolahan metadata geolokasi, pemetaan, dan dokumentasi proyek.

Nama anggota dan pembagian tugas secara lengkap dapat ditambahkan pada bagian ini.

## Lisensi

Proyek ini menggunakan lisensi **GNU Affero General Public License v3.0 (AGPL-3.0)**. Informasi lebih lanjut dapat dilihat pada file `LICENSE` di repository ini.
