"""Membuat 8 skenario uji pengguna dari DATA UJI nyata (kronologis). Kunci jawaban dipisah dari kartu skenario.
Jalankan setelah train_evaluate.py:  python make_scenarios.py"""
import numpy as np, pandas as pd
from pipeline_data import DESIGNS, build_table, chrono_split

tab = build_table("data/combined_Room1.csv"); _, te, _, _ = chrono_split(tab)
rng = np.random.default_rng(7)
pos = te[te.y == 1].sample(4, random_state=7); neg = te[te.y == 0].sample(4, random_state=7)
sc = pd.concat([pos, neg]).sample(frac=1, random_state=7).reset_index(drop=True)
sc["id"] = [f"S{i+1}" for i in range(len(sc))]; sc["set"] = ["1", "2"] * 4
sc["hari"] = sc.day_of_week.map(dict(enumerate(["Senin", "Selasa", "Rabu", "Kamis", "Jumat"])))
cols = ["id", "set", "hari", "hour"] + [f for f in DESIGNS["A_riwayat"] if f not in ("hour", "day_of_week")]
sc[cols].to_csv("outputs/skenario_kartu.csv", index=False)
sc[["id", "date", "hour", "y", "peak"]].rename(columns={"y": "kunci_dipakai"}).to_csv("outputs/skenario_KUNCI_jangan_dibuka.csv", index=False)
print(sc[cols].to_string(index=False))
