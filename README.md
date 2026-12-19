# RuangPintar

### Prediksi Penggunaan Ruang Kelas 1 Jam ke Depan untuk Rekomendasi Pengelolaan Ruang

RuangPintar adalah prototipe aplikasi berbasis *Machine Learning* untuk membantu pengelola ruang dan penjadwal kampus memperkirakan apakah suatu ruang akan digunakan pada satu jam berikutnya. Sistem mengolah riwayat penggunaan ruang, menghasilkan probabilitas okupansi, lalu menerjemahkannya menjadi rekomendasi tindakan: **Siapkan Ruang**, **Belum Pasti / Pantau**, atau **Kemungkinan Kosong / Lepas**.

Proyek ini dikembangkan sebagai Proyek Akhir Mata Kuliah Machine Learning, Program Studi Informatika, Fakultas Teknik, Universitas Bengkulu, 2026.

> \\\*\\\*Catatan penggunaan:\\\*\\\* RuangPintar merupakan prototipe alat bantu rekomendasi. Sistem bukan pengganti jadwal kuliah resmi atau sistem manajemen gedung. Hasil prediksi perlu dipertimbangkan bersama informasi operasional yang tersedia.

\---

## Daftar Isi

1. [Latar Belakang](#1-latar-belakang)
2. [Fitur Utama](#2-fitur-utama)
3. [Pengguna dan Ruang Lingkup](#3-pengguna-dan-ruang-lingkup)
4. [Alur Sistem](#4-alur-sistem)
5. [Metode dan Teknologi](#5-metode-dan-teknologi)
6. [Prasyarat dan Instalasi](#6-prasyarat-dan-instalasi)
7. [Struktur Folder](#7-struktur-folder)
8. [Dataset dan Pengolahan Data](#8-dataset-dan-pengolahan-data)
9. [Eksperimen dan Evaluasi Model](#9-eksperimen-dan-evaluasi-model)
10. [Tampilan dan Panduan Penggunaan](#10-tampilan-dan-panduan-penggunaan)
11. [Pengujian Pengguna dan Keterbatasan](#11-pengujian-pengguna-dan-keterbatasan)
12. [Tim Pengembang](#12-tim-pengembang)
13. [Referensi](#13-referensi)

\---

## 1\. Latar Belakang

Penggunaan ruang kelas maupun ruang bersama di lingkungan kampus tidak selalu merata sepanjang hari dan pekan. Pengelola ruang dapat mengalami kesulitan memperkirakan apakah suatu ruangan akan tetap digunakan atau kosong pada satu jam berikutnya. Pemeriksaan manual dan jadwal tetap belum selalu memberikan gambaran berdasarkan pola pemakaian aktual.

RuangPintar dikembangkan untuk memprediksi status penggunaan ruang pada slot satu jam berikutnya berdasarkan data sensor dan riwayat pemakaian. Ruang dinyatakan **terpakai** apabila puncak okupansi pada slot tersebut mencapai minimal satu orang.

Selain menampilkan peluang prediksi, aplikasi memberikan rekomendasi tindakan dan penjelasan faktor pendukung agar hasil model lebih mudah digunakan sebagai bahan pertimbangan pengelolaan ruang.

## 2\. Fitur Utama

### 2.1 Prediksi penggunaan ruang

* Memperkirakan kemungkinan ruang digunakan pada satu jam berikutnya.
* Menampilkan probabilitas prediksi dalam bentuk persentase.
* Menggunakan fitur historis penggunaan ruang sebagai masukan model.

### 2.2 Rekomendasi pengelolaan ruang

|Rekomendasi|Ambang probabilitas bawaan|Makna tindakan|
|-|-:|-|
|**Siapkan Ruang**|≥ 70%|Ruang berpeluang digunakan; persiapkan sebelum jam dimulai.|
|**Belum Pasti / Pantau**|30%–<70%|Pantau kondisi atau konfirmasi kepada penjadwal.|
|**Kemungkinan Kosong / Lepas**|< 30%|Ruang berpeluang kosong dan dapat dipertimbangkan untuk dilepas.|

Ambang rekomendasi dapat diubah melalui menu **Pengaturan**. Nilai di atas merupakan nilai bawaan yang dilaporkan pada prototipe.

### 2.3 Penjelasan faktor prediksi

* Menampilkan faktor yang paling berkontribusi terhadap hasil prediksi.
* Menyajikan ringkasan peluang dan faktor utama di kotak rekomendasi.
* Memberikan konteks tambahan agar pengguna tidak hanya melihat angka probabilitas.

### 2.4 Peringatan keterbatasan data

Aplikasi menampilkan pemberitahuan apabila beberapa informasi historis tidak diketahui. Peringatan ini mengingatkan pengguna agar menafsirkan hasil prediksi secara hati-hati.

### 2.5 Visualisasi pola ruang

Menyediakan visualisasi distribusi okupansi, aktivitas harian, pola penggunaan berdasarkan hari dan jam, serta hubungan jumlah perangkat WiFi dengan okupansi.

**Visualisasi eksplorasi data:**

|Distribusi Okupansi|Aktivitas Harian|
|-|-|
|!\[Distribusi okupansi](outputs/eda\_1\_distribusi.png)|!\[Aktivitas harian](outputs/eda\_2\_harian.png)|

|Peluang Ruang Terpakai (Heatmap)|WiFi vs Okupansi (Scatter Plot)|
|-|-|
|!\[Heatmap peluang ruang terpakai](outputs/eda\_3\_heatmap.png)|!\[Hubungan WiFi dan okupansi](outputs/eda\_4\_wifi.png)|

### 2.6 Hasil model dan analisis

Menampilkan perbandingan model, *permutation importance*, serta analisis kesalahan prediksi berdasarkan waktu.

### 2.7 Contoh cepat

Dashboard menyediakan contoh skenario untuk membantu pengguna mencoba kondisi seperti **Pagi Sepi**, **Siang Ramai**, dan **Sore Mulai Sepi**.

## 3\. Pengguna dan Ruang Lingkup

|Pengguna sasaran|Tujuan|
|-|-|
|Pengelola ruang|Memperkirakan penggunaan ruang dan menentukan kesiapan ruangan.|
|Penjadwal kampus|Mendapatkan informasi pendukung ketika mempertimbangkan ketersediaan ruang.|

**Ruang lingkup prototipe:**

* Prediksi dilakukan untuk satu ruang berdasarkan dataset ROBOD Room 1.
* Target prediksi adalah status terpakai atau tidak terpakai pada satu slot jam berikutnya.
* Aplikasi merupakan prototipe lokal dan tidak menyediakan autentikasi atau pembagian hak akses.
* Sistem tidak membaca jadwal kuliah resmi dan tidak melakukan pengendalian perangkat gedung.

## 4\. Alur Sistem

1. **Memuat dataset** — membaca data ROBOD Room 1 dengan interval pencatatan lima menit.
2. **Eksplorasi data** — memeriksa distribusi okupansi, pola harian, pola hari-jam, dan hubungan variabel sensor.
3. **Agregasi per jam** — mengubah data lima menit menjadi slot per jam pada rentang pukul 07.00–21.59.
4. **Pembentukan fitur** — membangun fitur historis menggunakan informasi yang tersedia sebelum slot prediksi dimulai.
5. **Validasi dan eksperimen** — membagi data secara kronologis dan membandingkan desain fitur serta algoritma.
6. **Penyimpanan model** — menyimpan model terpilih ke `model.joblib`.
7. **Input pengguna** — pengguna mengisi kondisi hari, jam, dan riwayat pemakaian pada Dashboard.
8. **Prediksi** — aplikasi menghitung probabilitas ruang terpakai.
9. **Rekomendasi** — probabilitas diterjemahkan menjadi tindakan dan disertai faktor pendukung.

## 5\. Metode dan Teknologi

### 5.1 Desain fitur

**Desain A — Riwayat penggunaan (7 fitur)**

* `hour`
* `day\\\_of\\\_week`
* `used\\\_prev\\\_hour`
* `peak\\\_prev\\\_hour`
* `hours\\\_used\\\_today`
* `same\\\_slot\\\_last\\\_week`
* `prev\\\_day\\\_used\\\_hours`

**Desain B — Riwayat dan sensor**

Menggunakan fitur riwayat Desain A dengan tambahan:

* `wifi\\\_prev\\\_1h`
* `wifi\\\_trend`
* `co2\\\_prev\\\_1h`
* `light\\\_prev\\\_1h`

Desain B digunakan untuk menguji apakah informasi sensor menambah kemampuan prediksi dibandingkan penggunaan fitur riwayat saja.

### 5.2 Algoritma dan pembanding

|Metode|Keterangan|
|-|-|
|Logistic Regression|Algoritma klasifikasi yang diuji pada Desain A dan Desain B.|
|Random Forest|Algoritma klasifikasi berbasis kumpulan pohon keputusan yang diuji pada kedua desain.|
|Baseline kelas mayoritas|Selalu memprediksi kelas mayoritas pada data latih.|
|Acuan persistensi|Menggunakan status penggunaan jam sebelumnya sebagai prediksi jam berikutnya.|

### 5.3 Teknologi

|Teknologi|Penggunaan|
|-|-|
|Python|Bahasa pemrograman utama.|
|Pandas dan NumPy|Pengolahan data dan operasi numerik.|
|Scikit-learn|Pipeline, imputasi, pelatihan, validasi, dan evaluasi model.|
|Matplotlib|Visualisasi data dan hasil eksperimen.|
|Joblib|Penyimpanan dan pemuatan model.|
|Streamlit|Antarmuka aplikasi web lokal.|
|Jupyter Notebook|Eksplorasi dan eksperimen.|

## 6\. Prasyarat dan Instalasi

### 6.1 Prasyarat

* Python 3.
* `pip`.
* Git (opsional, untuk melakukan clone repository).
* Browser web.

### 6.2 Clone repository

```bash
git clone <URL\\\_REPOSITORY>
cd Project\\\_UAS\\\_ML\\\_Ruang\\\_Kelas\\\_ROBOD-main
```

Ganti `<URL\\\_REPOSITORY>` dengan alamat repository GitHub proyek.

### 6.3 Buat dan aktifkan virtual environment

```bash
python -m venv .venv
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\\\\Scripts\\\\activate
```

### 6.4 Instal dependensi

```bash
pip install -r requirements.txt
```

### 6.5 Jalankan aplikasi

Pastikan `model.joblib` tersedia pada direktori utama proyek, kemudian jalankan:

```bash
streamlit run app.py
```

Buka alamat lokal yang ditampilkan Streamlit pada terminal.

### 6.6 Jalankan ulang eksperimen (opsional)

```bash
python train\\\_evaluate.py --data data/combined\\\_Room1.csv
```

Perintah tersebut menjalankan pengolahan data, EDA, eksperimen model, evaluasi, analisis kesalahan, dan penyimpanan model serta hasil pada folder `outputs/`.

Untuk membuat berkas skenario pengujian:

```bash
python make\\\_scenarios.py
```

## 7\. Struktur Folder

```text
Project\\\_UAS\\\_ML\\\_Ruang\\\_Kelas\\\_ROBOD-main/
│
├── .streamlit/
│   └── config.toml
│
├── data/
│   ├── combined\\\_Room1.csv
│   └── DATA.md
│
├── docs/
│   ├── images/
│   │   ├── dashboard-ruangpintar.png
│   │   ├── input-kondisi-ruang.png
│   │   └── peringatan-data-historis.png
│   ├── 01\\\_proposal\\\_1\\\_halaman.md
│   ├── 02\\\_template\\\_laporan.md
│   ├── 03\\\_uji\\\_pengguna.md
│   ├── 04\\\_logbook\\\_refleksi.md
│   └── Lembar\\\_Pengujian\\\_Pengguna\\\_RuangPintar.pdf
│
├── outputs/
│   ├── eda\\\_1\\\_distribusi.png
│   ├── eda\\\_2\\\_harian.png
│   ├── eda\\\_3\\\_heatmap.png
│   ├── eda\\\_4\\\_wifi.png
│   ├── error\\\_by\\\_date.csv
│   ├── error\\\_by\\\_day\\\_of\\\_week.csv
│   ├── error\\\_by\\\_hour.csv
│   ├── error\\\_terburuk.csv
│   ├── hasil\\\_model.csv
│   ├── kualitas\\\_data.json
│   ├── permutation\\\_importance.csv
│   ├── ringkasan.json
│   ├── skenario\\\_KUNCI\\\_jangan\\\_dibuka.csv
│   ├── skenario\\\_kartu.csv
│   └── uji\\\_harian.png
│
├── app.py
├── make\\\_scenarios.py
├── model.joblib
├── notebook\\\_eksperimen.ipynb
├── pipeline\\\_data.py
├── requirements.txt
└── train\\\_evaluate.py
```

|File / Folder|Fungsi|
|-|-|
|`app.py`|Aplikasi Streamlit, input pengguna, prediksi, rekomendasi, dan halaman visualisasi.|
|`pipeline\\\_data.py`|Membaca data, agregasi slot jam, pembentukan fitur historis, dan pemisahan kronologis.|
|`train\\\_evaluate.py`|EDA, pelatihan, validasi, evaluasi, analisis kesalahan, dan penyimpanan model.|
|`make\\\_scenarios.py`|Membuat skenario pengujian pengguna dari data uji.|
|`model.joblib`|Model terlatih beserta fitur dan informasi referensi yang digunakan aplikasi.|
|`data/`|Dataset dan keterangan sumber data.|
|`docs/`|Proposal, dokumentasi, lembar pengujian, dan gambar antarmuka.|
|`outputs/`|Grafik EDA, hasil evaluasi, analisis kesalahan, dan berkas skenario.|
|`notebook\\\_eksperimen.ipynb`|Notebook eksperimen dan eksplorasi.|
|`requirements.txt`|Daftar dependensi Python.|

## 8\. Dataset dan Pengolahan Data

### 8.1 Sumber dataset

Dataset berasal dari **ROBOD (Room-Level Occupancy and Building Operation Dataset)**, Room 1, National University of Singapore.

Berkas yang digunakan:

```text
data/combined\\\_Room1.csv
```

Karakteristik berdasarkan laporan:

* 8.352 baris dan 28 kolom pada data mentah.
* Interval pencatatan lima menit.
* Rentang tanggal 7 September–23 Desember 2021.
* Terdapat 29 hari kerja yang memiliki data.
* Terdapat celah data sekitar 69 hari.
* Sebanyak 78,9% baris mentah memiliki okupansi nol.

### 8.2 Target prediksi

Target dibentuk dari puncak okupansi pada slot jam berikutnya:

|Nilai target|Definisi|
|-|-|
|`0`|Tidak terpakai: puncak okupansi kurang dari 1 orang.|
|`1`|Terpakai: puncak okupansi minimal 1 orang.|

Target pada tabel hasil olahan disimpan sebagai `y`, sedangkan konsep target prediksi pada laporan disebut `occupied\\\_next\\\_hour`.

### 8.3 Pengolahan data dan pencegahan data leakage

* Data lima menit diagregasi berdasarkan tanggal dan jam.
* Fitur historis dibangun menggunakan informasi dari waktu sebelumnya.
* Fitur seperti `used\\\_prev\\\_hour` dan `peak\\\_prev\\\_hour` menggunakan pergeseran data (`shift`) per hari.
* Nilai hilang ditangani melalui imputasi median di dalam pipeline model.
* Parameter imputasi dipelajari dari data latih pada proses evaluasi.

Pembentukan fitur yang hanya menggunakan informasi sebelum slot prediksi dimaksudkan untuk menghindari *data leakage*.

## 9\. Eksperimen dan Evaluasi Model

### 9.1 Pembagian data kronologis

Data dipisahkan pada celah waktu terbesar, dengan batas pengujian 9 Desember 2021.

|Bagian|Jumlah hari|Proporsi slot terpakai|
|-|-:|-:|
|Latih|18 hari|57,8%|
|Uji|11 hari|12,1%|

Data uji terdiri dari 165 slot, dengan 20 slot terpakai. Pemilihan model pada data latih menggunakan *walk-forward cross-validation* agar urutan waktu tetap terjaga.

### 9.2 Perbandingan hasil model

Angka berikut diambil dari tabel hasil eksperimen pada laporan proyek.

|Model|Desain|CV F1|Precision Uji|Recall Uji|F1 Uji|Balanced Accuracy|PR-AUC|
|-|-|-:|-:|-:|-:|-:|-:|
|Baseline kelas mayoritas|–|–|0,121|1,000|0,216|0,500|0,121|
|Acuan persistensi|–|–|0,550|0,550|0,550|0,744|–|
|Logistic Regression|A (Riwayat)|0,820|0,267|0,400|0,320|0,624|0,283|
|**Random Forest**|**A (Riwayat)**|**0,865**|**0,500**|**0,550**|**0,524**|**0,737**|**0,376**|
|Logistic Regression|B (Sensor)|0,802|0,300|0,300|0,300|0,602|0,323|
|Random Forest|B (Sensor)|0,786|0,429|0,600|0,500|0,745|0,418|

Random Forest pada Desain A dipilih sebagai model terpilih karena memiliki CV F1 tertinggi (0,865) dan F1 uji tertinggi di antara model Machine Learning (0,524). Nilai F1 uji tersebut masih sedikit di bawah acuan persistensi (0,550). Oleh karena itu, hasil eksperimen tidak menunjukkan bahwa model ML selalu mengungguli pembanding sederhana pada data uji ini.

### 9.3 Matriks konfusi model terpilih

Matriks berikut menggunakan jumlah TP, FP, FN, dan TN yang tercantum pada laporan untuk Random Forest Desain A. Totalnya adalah 165 slot uji.

|Aktual \\ Prediksi|Prediksi Kosong (0)|Prediksi Terpakai (1)|
|-|-:|-:|
|**Aktual Kosong (0)**|**TN = 134**|**FP = 11**|
|**Aktual Terpakai (1)**|**FN = 9**|**TP = 11**|

Ringkasan:

* **True Negative (TN):** 134 slot kosong diprediksi kosong.
* **False Positive (FP):** 11 slot kosong diprediksi terpakai.
* **False Negative (FN):** 9 slot terpakai diprediksi kosong.
* **True Positive (TP):** 11 slot terpakai diprediksi terpakai.

### 9.4 Visualisasi matriks konfusi

Berikut visualisasi matriks konfusi Random Forest Desain A yang dibuat dari jumlah TN, FP, FN, dan TP pada laporan pengujian (165 slot).

!\[Matriks konfusi Random Forest Desain A](docs/images/matriks-konfusi-random-forest.png)

*TN = 134, FP = 11, FN = 9, dan TP = 11. Visualisasi ini dibuat dari angka laporan, bukan hasil simulasi atau data dummy.*

### 9.5 Kontribusi fitur

Berdasarkan *Permutation Importance* pada laporan, fitur yang memiliki nilai tertinggi adalah:

|Fitur|Importance|
|-|-:|
|`peak\\\_prev\\\_hour`|0,0818|
|`used\\\_prev\\\_hour`|0,0483|
|`same\\\_slot\\\_last\\\_week`|0,0038|
|`hours\\\_used\\\_today`|0,00003|

Hasil tersebut menunjukkan bahwa puncak okupansi dan status penggunaan pada jam sebelumnya merupakan fitur yang paling berpengaruh dalam eksperimen ini.

### 9.6 Analisis kesalahan

Pada 165 slot uji, model menghasilkan 20 kesalahan, yaitu 11 *False Positive* dan 9 *False Negative*. Kesalahan antara lain muncul ketika ruang yang sebelumnya kosong tiba-tiba digunakan, atau ruang yang sebelumnya digunakan berhenti dipakai pada jam berikutnya.

## 10\. Tampilan dan Panduan Penggunaan

### 10.1 Dashboard RuangPintar

Tampilan berikut merupakan tangkapan layar aplikasi yang disertakan pada bagian bukti tampilan di dokumen pengujian pengguna revisi.

!\[Dashboard RuangPintar](docs/images/dashboard-ruangpintar.png)

*Dashboard menampilkan probabilitas prediksi, rekomendasi tindakan, ringkasan faktor, serta informasi pola penggunaan.*

### 10.2 Input kondisi ruang

!\[Input kondisi ruang](docs/images/input-kondisi-ruang.png)

*Pengguna mengisi informasi historis dan kondisi ruang sebagai masukan prediksi.*

### 10.3 Peringatan data historis

!\[Peringatan data historis](docs/images/peringatan-data-historis.png)

*Tampilan setelah revisi yang memberi peringatan ketika beberapa informasi historis tidak diketahui.*

### 10.4 Tampilan tambahan aplikasi

Berikut tangkapan layar tambahan antarmuka RuangPintar untuk memperlihatkan tampilan dashboard dan ringkasan prediksi.

!\[Tampilan dashboard tambahan 1](docs/images/dashboard-tampilan-2.png)

!\[Tampilan dashboard tambahan 2](docs/images/dashboard-tampilan-3.png)

### 10.5 Menu aplikasi

|Menu|Fungsi|
|-|-|
|Dashboard|Mengisi kondisi ruang dan melihat prediksi serta rekomendasi.|
|Pola Ruang|Melihat visualisasi distribusi okupansi, aktivitas harian, heatmap, dan hubungan WiFi dengan okupansi.|
|Hasil Model|Melihat perbandingan model, *permutation importance*, kesalahan per jam, dan grafik uji harian.|
|Pengaturan|Mengubah batas peluang untuk kategori rekomendasi.|

### 10.6 Langkah penggunaan

1. Jalankan aplikasi dengan `streamlit run app.py`.
2. Buka alamat lokal yang ditampilkan Streamlit.
3. Pilih menu **Dashboard**.
4. Tentukan hari dan jam yang akan diprediksi.
5. Masukkan status penggunaan dan puncak okupansi pada jam sebelumnya.
6. Masukkan total jam ruang telah digunakan pada hari tersebut.
7. Isi informasi slot yang sama pada minggu sebelumnya dan hari kerja sebelumnya apabila tersedia.
8. Perhatikan probabilitas, rekomendasi tindakan, faktor utama, dan peringatan data.
9. Gunakan hasil sebagai bahan pertimbangan, bukan keputusan mutlak.

## 11\. Pengujian Pengguna dan Keterbatasan

### 11.1 Pengujian pengguna

Pengujian dilakukan pada 17 Desember 2026 dengan dua penguji simulasi. Masing-masing mengerjakan delapan skenario melalui rancangan silang: sebagian skenario dikerjakan tanpa aplikasi dan sebagian menggunakan RuangPintar.

Ringkasan hasil pada lembar pengujian:

|Ukuran|Tanpa aplikasi|Dengan RuangPintar|
|-|-:|-:|
|Keputusan cocok dengan kunci|5 dari 8 (62,5%)|6 dari 8 (75,0%)|
|Keputusan “Belum yakin”|2|0|
|Rata-rata waktu keputusan|21,63 detik|12,25 detik|

Hasil tersebut memperlihatkan waktu keputusan rata-rata lebih singkat ketika menggunakan aplikasi. Namun, perbedaan ketepatan hanya satu keputusan pada sampel kecil, sehingga hasil ini bersifat ilustratif dan tidak dapat digeneralisasi.

### 11.2 Revisi berdasarkan umpan balik

Dua revisi antarmuka yang dicatat dalam lembar pengujian:

1. Menambahkan banner peringatan ketika data historis tertentu tidak diketahui.
2. Menggabungkan persentase peluang dan dua faktor utama ke dalam kotak rekomendasi agar lebih mudah terlihat.

Revisi tersebut mengubah penyajian antarmuka dan tidak mengubah bobot model.

### 11.3 Keterbatasan

* Dataset hanya berasal dari satu ruang, yaitu ROBOD Room 1.
* Data yang tersedia mencakup 29 hari kerja pada periode 2021 dan memiliki celah waktu yang panjang.
* Proporsi slot terpakai pada data latih dan uji berubah tajam, dari 57,8% menjadi 12,1%.
* Model tidak menggunakan jadwal perkuliahan resmi, sehingga tidak dapat mengetahui kelas yang baru dimulai secara mendadak.
* Data uji hanya memiliki 20 slot terpakai.
* Uji pengguna hanya melibatkan dua penguji dan delapan pengamatan per kondisi.
* Dampak revisi antarmuka belum diuji ulang setelah perubahan.

Karena keterbatasan tersebut, prediksi RuangPintar sebaiknya dipakai sebagai informasi pendukung dan perlu dikonfirmasi dengan kondisi operasional sebenarnya.

## 12\. Tim Pengembang

Proyek ini dikembangkan oleh mahasiswa Program Studi Informatika, Fakultas Teknik, Universitas Bengkulu.

|No.|Nama|NPM|
|-:|-|-|
|1|Judika Ebenezer Sianturi|G1A024031|
|2|Lovien Najla Dhafiyah|G1A024055|
|3|Tri Haiji Januarli|G1A024069|

## 13\. Referensi

1. Tekler, Z. D., Ono, E., Peng, Y., dkk. (2022). *ROBOD, room-level occupancy and building operation dataset*. Building Simulation, 15(12), 2127–2137. https://doi.org/10.1007/s12273-022-0925-9
2. Pedregosa, F., dkk. (2011). Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830.
3. Streamlit. *Dokumentasi Streamlit*. https://docs.streamlit.io

\---

**RuangPintar — Prediksi Cerdas untuk Mendukung Pengelolaan Ruang Kelas.**



