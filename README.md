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

## Crack-seg (training dan evaluasi model)

Dataset Crack-seg dari Ultralytics berisi foto retak pada jalan dan tembok dengan label polygon, 1 kelas (crack). Sumber aslinya adalah dataset "crack" di Roboflow Universe (2022).

Bagian	Jumlah gambar
Train	3.717
Validasi	200
Test	112
Total	4.029

Dataset terunduh otomatis lewat crack-seg.yaml bawaan Ultralytics. Label polygon yang sama dipakai untuk kedua model: pada model deteksi, polygon otomatis diubah menjadi bounding box.

## Dataset
Crack-seg (training dan evaluasi model)

Dataset Crack-seg dari Ultralytics berisi foto retak pada jalan dan tembok dengan label polygon, 1 kelas (crack). Sumber aslinya adalah dataset "crack" di Roboflow Universe (2022).

Bagian	Jumlah gambar
Train	3.717
Validasi	200
Test	112
Total	4.029

Dataset terunduh otomatis lewat crack-seg.yaml bawaan Ultralytics. Label polygon yang sama dipakai untuk kedua model: pada model deteksi, polygon otomatis diubah menjadi bounding box.

## Metode

Dua model di-fine-tune dari bobot pretrained YOLO26n (Ultralytics), masing-masing pada dataset yang sama:

                Model deteksi	Model segmentasi
Bobot awal	    yolo26n.pt	    yolo26n-seg.pt
Hasil training	best_det.pt	    best_seg.pt
Keluaran	    bounding box	bounding box dan mask

Pengaturan training (sama untuk keduanya): maksimal 100 epoch, early stopping patience=20, imgsz=640, batch=16, seed=0, optimizer auto (AdamW), GPU Tesla T4 di Kaggle. Kode lengkap ada di folder notebooks/.

Evaluasi
- mAP box dan mask pada 112 gambar test (model.val(split="test")).
- Kecepatan per foto pada test set dengan batch=1. Waktu total mencakup preprocess, inferensi, dan postprocess. Diukur di GPU Tesla T4, bukan di laptop.
- Error estimasi luas: luas retak (% area foto) dari prediksi dibandingkan dengan luas dari label asli. Untuk model deteksi, luas dihitung dari seluruh area bounding box. Threshold kepercayaan conf=0,25.
- Prioritas: ambang rendah/sedang/tinggi ditentukan dari persentil 33,33 dan 66,67 luas label di data train, bukan dari test, lalu diuji di test.

## Hasil

Perbandingan model (test set, 112 gambar, Tesla T4)

Metrik	                            Deteksi	Segmentasi
Box mAP50	                        0,741	0,732
Box mAP50-95	                    0,563	0,541
Mask mAP50                          -   	0,621
Mask mAP50-95   	                -   	0,233
Waktu inferensi per foto	        12,3 ms	15,9 ms
Waktu total per foto	            14,6 ms	19,0 ms
FPS                             	68,7	52,6
Rata-rata error luas (poin persen)	20,29	0,69

Temuan utama:

- Kemampuan menemukan retak hampir sama (selisih box mAP50 hanya 0,009).
- Model deteksi lebih cepat, tetapi segmentasi tetap real-time pada GPU ini.
- Luas dari bounding box tidak dapat dipakai: totalnya sekitar 11 kali luas asli karena latar di dalam kotak ikut terhitung. Luas dari mask lebih dekat ke luas asli pada 110 dari 112 gambar.
- Karena sistem membutuhkan estimasi luas, model segmentasi dipilih untuk aplikasi.

Estimasi luas (model segmentasi)
- Luas retak asli di test set hanya sekitar 0,4% sampai 5,8% dari foto (rata-rata 1,98%).
- Rata-rata error 0,69 poin persen terlihat kecil, tetapi median error relatifnya sekitar 28%. Estimasi luas bersifat perkiraan kasar, bukan pengukuran.
Prioritas kerusakan

Sebaran luas label di data train (3.717 gambar): minimum 0,348%, median 1,809%, maksimum 10,902%.

Prioritas	Aturan luas	                Jumlah gambar train
Rendah  	< 1,383%    	            1.239
Sedang	    1,383% sampai < 2,335%	    1.238
Tinggi	    ≥ 2,335%	                1.240

Hasil di test set (baris = prioritas label, kolom = prioritas prediksi):

	Rendah	Sedang	Tinggi
Rendah	28	16	3
Sedang	4	14	10
Tinggi	3	12	22

- Prioritas prediksi sama dengan label pada 64 dari 112 foto (57,1%).
- Meleset satu tingkat pada 42 foto dan dua tingkat pada 6 foto, sehingga 94,6% foto paling jauh meleset satu tingkat.
- Bias model: rata-rata selisih bertanda (luas prediksi dikurangi luas asli) adalah +0,119 poin persen dan median +0,266 poin, dengan 74 foto kebesaran dan 38 foto kekecilan. Model cenderung sedikit melebihkan   luas, tetapi bias ini kecil. Penyebab utama prioritas meleset adalah error acak (rata-rata error mutlak 0,69 poin) yang hampir sama besar dengan lebar kelompok sedang (sekitar 0,95 poin).

Analisis kasus gagal
- Retak tidak terdeteksi sama sekali oleh segmentasi pada 2 gambar: 1839.rf... dan 1921.rf... (label 1,10% dan 0,84%).
- Salah ukur terbesar: 3306.rf... (asli 0,79%, prediksi 4,96%), 3067.rf... (asli 5,53%, prediksi 2,24%), 2426.rf... (asli 1,02%, prediksi 4,21%), dan 1616.rf... (asli 1,63%, prediksi 4,29%).

## Keterbatasan
- Model dilatih hanya pada Crack-seg (foto retak jalan dan tembok), sehingga hasil di foto lapangan bisa lebih rendah daripada angka test.
- Mask mAP50-95 rendah (0,233): lokasi retak umumnya ditemukan, tetapi tepi mask pada retak tipis belum presisi.
- Estimasi luas bersifat perkiraan kasar (median error relatif sekitar 28%) dan menjadi penyebab prioritas yang meleset (akurasi prioritas 57,1%).
- Kecepatan diukur di GPU Tesla T4, sehingga di laptop akan berbeda.

## Struktur Folder

```text
deteksi-retak-jalan/
├── app.py
├── models/
│   └── README.md
├── src/
│   ├── exif_utils.py
│   └── peta.py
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
