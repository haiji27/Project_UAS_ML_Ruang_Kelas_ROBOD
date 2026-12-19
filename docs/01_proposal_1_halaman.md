# Lampiran A. Proposal (1 halaman)
**Judul:** Prediksi Penggunaan Ruang Kelas 1 Jam ke Depan untuk Rekomendasi Pengelolaan Ruang
**Anggota/NPM:** ........ (project individu; konfirmasi ke dosen)

| Komponen | Isian |
|---|---|
| Masalah, pengguna, solusi saat ini | Ruang dipakai tidak merata sepanjang hari dan pekan; pengelola sulit tahu ruang mana akan kosong. Pengguna: pengelola ruang/penjadwal. Solusi saat ini: jadwal tetap dan pemeriksaan manual, tanpa prediksi pemakaian jangka pendek. |
| Asumsi awal dan bukti yang dibutuhkan | A1: pola pemakaian per hari dan jam cukup stabil (bukti: heatmap, uji kronologis). A2: pemakaian jam sebelumnya adalah prediktor kuat (bukti: permutation importance, perbandingan dengan baseline persistensi). A3: sensor WiFi/CO2 menambah akurasi di atas riwayat saja (bukti: Desain A vs B). A4: data cukup untuk generalisasi (bukti: kualitas data, pergeseran distribusi). |
| Sumber dataset dan target | ROBOD Room 1, NUS (Tekler dkk., 2022), interval 5 menit, diagregasi per jam. Target: ruang terpakai (puncak okupansi ≥ 1 orang) pada slot jam berikutnya. |
| Dua alternatif desain dan pilihan awal | Desain A: hanya fitur riwayat pemakaian (murah, tanpa sensor tambahan). Desain B: riwayat + sensor (WiFi, CO2, lampu). Pilihan awal: A, karena paling mudah diterapkan di kampus; dikonfirmasi lewat CV. |
| Kontribusi inovasi dan ukuran efektivitas | Fitur turunan riwayat harian, rekomendasi tindakan tiga tingkat, penjelasan prediksi. Efektivitas (2 penguji, 8 skenario nyata dari data uji): waktu keputusan dan ketepatan keputusan dengan vs tanpa aplikasi. Tidak menyimpulkan dampak luas. |
