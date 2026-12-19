# Prediksi Penggunaan Ruang Kelas (Project Akhir Machine Learning)
Memprediksi apakah sebuah ruang akan **dipakai pada jam berikutnya** (slot 1 jam, 07.00–21.59) dan memberi rekomendasi tindakan
(siapkan ruang / pantau / lepas untuk peminjaman). Data: ROBOD Room 1, NUS (lihat `data/DATA.md`).

## Menjalankan
```
pip install -r requirements.txt
python train_evaluate.py --data data/combined_Room1.csv     # EDA, model, evaluasi -> outputs/, model.joblib
python make_scenarios.py                                      # skenario uji pengguna dari data uji nyata
streamlit run app.py                                          # prototipe
jupyter notebook notebook_eksperimen.ipynb                    # notebook eksperimen (membaca data dan outputs/)
```

## Desain eksperimen
- Satu baris = satu slot jam. Target `y` = 1 bila puncak okupansi pada jam itu ≥ 1 orang.
- Semua fitur hanya memakai informasi sebelum slot dimulai (`pipeline_data.py`, memakai shift per hari).
- **Split kronologis** pada celah waktu terbesar data: sebelum celah = latih (18 hari), sesudahnya = uji (11 hari).
- Imputasi dan scaling berada di dalam Pipeline, hanya dipelajari dari data latih.
- **Baseline:** kelas mayoritas. Acuan tambahan: persistensi (status sama dengan jam lalu).
- **Dua desain × dua algoritma:** Desain A (riwayat pemakaian) dan B (riwayat + sensor WiFi/CO2/lampu) × Regresi Logistik dan Random Forest.
- Pemilihan model memakai walk-forward CV (4 lipatan blok hari) pada data latih saja; data uji dipakai sekali.
- Metrik: precision, recall, F1, balanced accuracy, PR-AUC, plus jumlah salah alarm (FP) dan terlewat (FN).
- **Kontribusi:** fitur turunan (`hours_used_today`, `wifi_trend`, `prev_day_used_hours`), rekomendasi tindakan tiga tingkat, dan penjelasan prediksi berbahasa awam.
- Model untuk aplikasi dilatih ulang pada seluruh data; angka evaluasi berasal dari model yang dilatih pada data latih saja.

## Uji pengguna
Lembar pengujian (8 skenario, 2 penguji, revisi, dan bukti tampilan): `docs/Lembar_Pengujian_Pengguna_RuangPintar.pdf`.
