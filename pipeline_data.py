"""Membangun tabel slot-jam dari data ROBOD (Room 1) dan fitur yang hanya memakai informasi SEBELUM slot dimulai."""
import numpy as np, pandas as pd

MIN_PEOPLE = 1                      # slot dianggap "terpakai" bila puncak okupansi >= MIN_PEOPLE
HOURS = range(7, 22)                # slot jam 07:00-21:59
HIST = ["hour", "day_of_week", "used_prev_hour", "peak_prev_hour", "hours_used_today",
        "same_slot_last_week", "prev_day_used_hours"]
SENS = ["wifi_prev_1h", "wifi_trend", "co2_prev_1h", "light_prev_1h"]
DESIGNS = {"A_riwayat": HIST, "B_riwayat_sensor": HIST + SENS}

def load_raw(path):
    raw = pd.read_csv(path)
    raw["ts"] = pd.to_datetime(raw["timestamp"].str.replace(r"\s*\+08:00$", "", regex=True))
    return raw

def build_table(path):
    raw = load_raw(path)
    raw["date"] = raw.ts.dt.normalize(); raw["hour"] = raw.ts.dt.hour
    h = (raw.groupby(["date", "hour"])
            .agg(peak=("occupant_count", "max"), wifi=("wifi_connected_devices", "mean"),
                 co2=("indoor_co2", "mean"), light=("lighting_energy", "mean")).reset_index()
            .sort_values(["date", "hour"]).reset_index(drop=True))
    h["used"] = (h.peak >= MIN_PEOPLE).astype(int)
    g = h.groupby("date")
    # --- semua fitur memakai shift(): hanya informasi jam-jam SEBELUMNYA ---
    h["used_prev_hour"] = g.used.shift(1)
    h["peak_prev_hour"] = g.peak.shift(1)
    h["hours_used_today"] = g.used.cumsum() - h.used            # jam terpakai sebelum slot ini (FITUR BARU)
    h["wifi_prev_1h"] = g.wifi.shift(1)
    h["wifi_trend"] = g.wifi.shift(1) - g.wifi.shift(2)          # (FITUR BARU) arah perubahan WiFi
    h["co2_prev_1h"] = g.co2.shift(1)
    h["light_prev_1h"] = g.light.shift(1)
    key = h.set_index(["date", "hour"]).used
    idx = pd.MultiIndex.from_arrays([h.date - pd.Timedelta(days=7), h.hour])
    h["same_slot_last_week"] = key.reindex(idx).to_numpy()       # NaN bila minggu lalu tak ada data
    daily = h[h.hour.isin(HOURS)].groupby("date").used.sum()
    prev = {}
    days = list(daily.index)
    for i, d in enumerate(days):
        prev[d] = daily.iloc[i - 1] if i > 0 and (d - days[i - 1]).days <= 4 else np.nan
    h["prev_day_used_hours"] = h.date.map(prev)                  # (FITUR BARU) aktivitas hari kerja sebelumnya
    h["day_of_week"] = h.date.dt.dayofweek
    out = h[h.hour.isin(HOURS)].copy()
    return out.rename(columns={"used": "y"}).reset_index(drop=True)

def chrono_split(df):
    """Pemisahan kronologis di celah waktu terbesar pada data (hari-hari sebelum celah = latih, sesudahnya = uji)."""
    days = np.sort(df.date.unique())
    gaps = np.diff(days).astype("timedelta64[D]").astype(int)
    cut = days[int(np.argmax(gaps)) + 1]
    return df[df.date < cut].copy(), df[df.date >= cut].copy(), pd.Timestamp(cut), int(gaps.max())
