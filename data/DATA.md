# Sumber dan deskripsi data
**Dataset:** ROBOD, room-level occupancy and building operation dataset (Room 1), National University of Singapore.
**Rujukan:** Tekler ZD, Ono E, Peng Y, et al. (2022). ROBOD, room-level occupancy and building operation dataset. *Building Simulation*, 15(12), 2127–2137. https://doi.org/10.1007/s12273-022-0925-9
**Lisensi/ketentuan:** ........ (WAJIB diisi dari halaman unduhan dataset; pastikan penggunaan akademik diperbolehkan)
**File:** `combined_Room1.csv` (interval 5 menit, zona waktu +08:00, 8.352 baris, 28 kolom).
**Etika:** data sensor tingkat ruang, tanpa identitas individu.

## Kolom (satuan: periksa pada dokumentasi ROBOD sebelum dicantumkan di laporan)
| Kelompok | Kolom |
|---|---|
| Waktu | timestamp |
| Lingkungan dalam ruang | voc, sound_pressure_level, indoor_relative_humidity, air_temperature, illuminance, pm2.5, indoor_co2 |
| Sensor penghuni | wifi_connected_devices, occupant_presence, occupant_count (target dasar) |
| Energi | ceiling_fan_energy, lighting_energy, plug_load_energy, chilled_water_energy, fcu_fan_energy |
| Sistem HVAC | temp_setpoint, fcu_fan_speed, supply_air_pressure, supply_air_temperature |
| Cuaca luar | baromatic_pressure, dry_bulb_temp, global_horizontal_solar_radiation, wind_direction, wind_speed, outdoor_co2, rainfall_raw, outdoor_relative_humidity |

## Temuan kualitas data (dari `outputs/kualitas_data.json`, dihasilkan oleh kode)
- Hanya 29 hari berisi data (hari kerja saja), dengan celah ±69 hari antara 1 Okt dan 9 Des 2021.
- Sekitar 79% pengamatan bernilai okupansi 0.
- Kolom sensor lingkungan memiliki sedikit nilai hilang (±14 baris).
