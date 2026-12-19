"""EDA -> baseline -> 2 desain x 2 algoritma -> evaluasi -> analisis kesalahan -> simpan model.
Pemakaian: python train_evaluate.py --data data/combined_Room1.csv"""
import argparse, json
from pathlib import Path
import joblib, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, balanced_accuracy_score, confusion_matrix,
                             f1_score, precision_score, recall_score)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from pipeline_data import DESIGNS, build_table, chrono_split, load_raw

OUT = Path("outputs"); OUT.mkdir(exist_ok=True)
HARI = ["Sen", "Sel", "Rab", "Kam", "Jum"]

def score(y, pred, proba=None):
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    d = {"precision": precision_score(y, pred, zero_division=0), "recall": recall_score(y, pred, zero_division=0),
         "F1": f1_score(y, pred, zero_division=0), "balanced_acc": balanced_accuracy_score(y, pred),
         "TP": tp, "FP": fp, "FN": fn, "TN": tn}
    if proba is not None and len(set(y)) > 1: d["PR_AUC"] = average_precision_score(y, proba)
    return {k: float(v) for k, v in d.items()}

def make_model(kind):
    imp = SimpleImputer(strategy="median", add_indicator=True)
    if kind == "LogReg":
        return Pipeline([("imp", imp), ("sc", StandardScaler()),
                         ("m", LogisticRegression(max_iter=2000, class_weight="balanced"))])
    return Pipeline([("imp", imp), ("m", RandomForestClassifier(
        n_estimators=300, min_samples_leaf=3, class_weight="balanced_subsample", random_state=42, n_jobs=-1))])

def wf_splits(dates, folds=4):
    """Walk-forward per blok hari: latih pada hari-hari awal, uji pada blok hari berikutnya."""
    days = np.sort(dates.unique()); bs = max(2, len(days) // 6); start = len(days) - folds * bs
    for k in range(folds):
        tr, te = days[:start + k * bs], days[start + k * bs: start + (k + 1) * bs]
        yield np.where(dates.isin(tr))[0], np.where(dates.isin(te))[0]

def eda(path, tab):
    raw = load_raw(path); raw["date"] = raw.ts.dt.normalize()
    plt.figure(figsize=(6, 4)); plt.hist(raw.occupant_count, bins=40); plt.yscale("log")
    plt.xlabel("occupant_count (per 5 menit)"); plt.ylabel("frekuensi (log)")
    plt.title(f"Distribusi okupansi: {np.mean(raw.occupant_count == 0):.0%} data bernilai 0")
    plt.tight_layout(); plt.savefig(OUT / "eda_1_distribusi.png", dpi=130); plt.close()
    d = raw.groupby("date").occupant_count.agg(lambda s: (s > 0).mean() * 24)
    plt.figure(figsize=(10, 4)); plt.bar(range(len(d)), d.values)
    plt.xticks(range(len(d)), [x.strftime("%d/%m") for x in d.index], rotation=90, fontsize=7)
    plt.ylabel("jam terpakai per hari (perkiraan)"); plt.title("Aktivitas harian: ada celah ±68 hari antara Okt dan Des 2021")
    plt.tight_layout(); plt.savefig(OUT / "eda_2_harian.png", dpi=130); plt.close()
    hm = tab.pivot_table("y", "day_of_week", "hour", aggfunc="mean")
    plt.figure(figsize=(8, 3.5)); plt.imshow(hm.values, aspect="auto"); plt.colorbar(label="proporsi slot terpakai")
    plt.xticks(range(len(hm.columns)), hm.columns); plt.yticks(range(len(hm.index)), [HARI[i] for i in hm.index])
    plt.xlabel("jam mulai"); plt.title("Peluang ruang terpakai: hari x jam"); plt.tight_layout()
    plt.savefig(OUT / "eda_3_heatmap.png", dpi=130); plt.close()
    plt.figure(figsize=(5, 4)); s = raw.sample(3000, random_state=0)
    plt.scatter(s.wifi_connected_devices, s.occupant_count, s=6, alpha=.4)
    plt.xlabel("wifi_connected_devices"); plt.ylabel("occupant_count")
    plt.title(f"WiFi vs okupansi (r = {raw.wifi_connected_devices.corr(raw.occupant_count):.2f})")
    plt.tight_layout(); plt.savefig(OUT / "eda_4_wifi.png", dpi=130); plt.close()
    q = {"baris_mentah": len(raw), "rentang": [str(raw.ts.min()), str(raw.ts.max())], "hari_ada_data": int(raw.date.nunique()),
         "persen_nol": float(np.mean(raw.occupant_count == 0)), "missing_per_kolom": raw.isna().sum()[lambda s: s > 0].to_dict()}
    json.dump(q, open(OUT / "kualitas_data.json", "w"), indent=2, default=str)

def main(path):
    tab = build_table(path); eda(path, tab)
    tr, te, cut, gap = chrono_split(tab)
    print(f"Pemisahan kronologis di celah {gap} hari. Latih: {tr.date.nunique()} hari/{len(tr)} slot (< {cut.date()}), "
          f"Uji: {te.date.nunique()} hari/{len(te)} slot")
    print(f"Proporsi terpakai: latih {tr.y.mean():.1%}, uji {te.y.mean():.1%}  <- pergeseran distribusi")
    ytr, yte = tr.y.values, te.y.values
    rows, models = [], {}
    # --- baseline wajib + acuan persistensi ---
    maj = DummyClassifier(strategy="most_frequent").fit(tr[["hour"]], ytr)
    rows.append({"model": "Baseline: kelas mayoritas", "desain": "-", "CV_F1": np.nan,
                 **score(yte, maj.predict(te[["hour"]]), maj.predict_proba(te[["hour"]])[:, 1])})
    pers = te.used_prev_hour.fillna(0).astype(int).values
    rows.append({"model": "Acuan: persistensi (sama dgn jam lalu)", "desain": "-", "CV_F1": np.nan, **score(yte, pers)})
    # --- 2 desain x 2 algoritma; pilih lewat walk-forward CV pada data LATIH saja ---
    for dn, feats in DESIGNS.items():
        for kind in ["LogReg", "RandomForest"]:
            cvf = []
            for a, b in wf_splits(tr.date):
                m = clone(make_model(kind)).fit(tr.iloc[a][feats], ytr[a])
                cvf.append(f1_score(ytr[b], m.predict(tr.iloc[b][feats]), zero_division=0))
            m = make_model(kind).fit(tr[feats], ytr); models[(dn, kind)] = m
            pr = m.predict_proba(te[feats])[:, 1]
            rows.append({"model": kind, "desain": dn, "CV_F1": float(np.mean(cvf)), **score(yte, (pr >= .5).astype(int), pr)})
    res = pd.DataFrame(rows); res.to_csv(OUT / "hasil_model.csv", index=False)
    print(res.round(3).to_string(index=False))
    cand = res.dropna(subset=["CV_F1"]).sort_values("CV_F1", ascending=False).iloc[0]
    best = (cand.desain, cand.model); feats = DESIGNS[best[0]]
    print("\nModel terpilih berdasarkan CV_F1 pada data latih:", best)
    bm = models[best]; te = te.copy(); te["proba"] = bm.predict_proba(te[feats])[:, 1]; te["pred"] = (te.proba >= .5).astype(int)
    te["err"] = te.pred != te.y; te["fp"] = (te.pred == 1) & (te.y == 0); te["fn"] = (te.pred == 0) & (te.y == 1)
    for col in ["hour", "day_of_week", "date"]:
        te.groupby(col)[["fp", "fn", "y"]].sum().to_csv(OUT / f"error_by_{col}.csv")
    te["confidence_error"] = (te.proba - te.y).abs()
    te.sort_values("confidence_error", ascending=False).head(15)[["date", "hour", "y", "proba", "peak"] + feats].to_csv(
        OUT / "error_terburuk.csv", index=False)
    d = te.groupby("date").agg(aktual=("y", "sum"), prediksi=("pred", "sum")); x = np.arange(len(d))
    plt.figure(figsize=(9, 4)); plt.bar(x - .2, d.aktual, .4, label="aktual"); plt.bar(x + .2, d.prediksi, .4, label="prediksi")
    plt.xticks(x, [i.strftime("%d/%m") for i in d.index], rotation=90); plt.ylabel("jam terpakai"); plt.legend()
    plt.title(f"Data uji: jam terpakai per hari ({best[1]}, {best[0]})"); plt.tight_layout()
    plt.savefig(OUT / "uji_harian.png", dpi=130); plt.close()
    pi = permutation_importance(bm, te[feats], te.y, n_repeats=20, random_state=0, scoring="average_precision")
    pd.Series(pi.importances_mean, feats).sort_values(ascending=False).to_csv(OUT / "permutation_importance.csv", header=["importance"])
    # model akhir untuk aplikasi: dilatih ulang pada SELURUH data (angka evaluasi di atas berasal dari model latih saja)
    final = clone(make_model(best[1])).fit(tab[feats], tab.y)
    ref = {c: float(np.nanmedian(tab[c])) for c in feats}
    joblib.dump({"model": final, "features": feats, "ref": ref, "design": best[0], "algo": best[1]}, "model.joblib")
    json.dump({"split": {"celah_hari": gap, "batas_uji": str(cut.date()), "hari_latih": int(tr.date.nunique()), "hari_uji": int(te.date.nunique()),
                         "terpakai_latih": float(tr.y.mean()), "terpakai_uji": float(te.y.mean())},
               "terpilih": list(best)}, open(OUT / "ringkasan.json", "w"), indent=2)
    print("Selesai. Lihat folder outputs/")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--data", required=True); main(ap.parse_args().data)
