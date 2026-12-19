"""Prototipe v3: dashboard prediksi penggunaan ruang 1 jam ke depan.
Jalankan: python -m streamlit run app.py"""
import html
import joblib, numpy as np, pandas as pd, streamlit as st
from pathlib import Path

st.set_page_config(page_title="RuangPintar", layout="wide")

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');
html,body,.stApp,.stApp p,.stApp label,.stApp button,.stApp h1,.stApp h3{font-family:'Plus Jakarta Sans',sans-serif}
.block-container{padding:3.2rem 1.6rem 2rem;max-width:1440px}
[data-testid="stSidebar"]{background:#14214a}
[data-testid="stSidebar"] *{color:#fff}
[data-testid="stSidebar"] button{justify-content:flex-start;border:0;background:transparent;min-height:44px;padding:0 14px}
[data-testid="stSidebar"] button>div{justify-content:flex-start}
[data-testid="stSidebar"] button:hover{background:#22346b}
[data-testid="stSidebar"] button[kind="primary"]{background:#3d52e0}
[class*="st-key-card"]{background:#fff;border-radius:16px;box-shadow:0 4px 18px rgba(20,33,74,.06)}
.brand{font-size:1.35rem;font-weight:800;margin-bottom:18px}
.box{background:#fff;border-radius:16px;padding:16px 18px;box-shadow:0 4px 18px rgba(20,33,74,.06);margin-bottom:12px}
.sec{font-weight:800;margin-bottom:8px}
.track{height:7px;border-radius:6px;background:#e8ebf7;overflow:hidden}.track i{display:block;height:100%;background:#3d52e0}
.donut{width:136px;height:136px;border-radius:50%;margin:4px auto 12px;display:flex;align-items:center;justify-content:center}
.donut div{width:108px;height:108px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;font-size:1.8rem;font-weight:800}
.row{display:flex;justify-content:space-between;gap:10px;padding:9px 0;border-bottom:1px solid #eef0f8;font-size:.86rem}
.rec{border-radius:12px;padding:12px 14px;font-size:.88rem}
.hist{display:flex;align-items:flex-end;gap:3px;height:110px;margin-top:6px}
.hist .col{flex:1;height:100%;display:flex;flex-direction:column;justify-content:flex-end;text-align:center;font-size:.6rem}
.hist .b{border-radius:4px 4px 0 0}
.box{color:#14214a}
.hero{display:flex;align-items:center;justify-content:space-between;gap:24px;padding:22px 28px}
.hero .txt{flex:1;min-width:0}
.hero h1{font-size:1.75rem;line-height:1.25;font-weight:800;padding:0;margin:0 0 6px;color:#14214a}
.hero p{margin:0;color:#5c678a;font-size:.95rem}
.hero img{width:32%;min-width:150px;max-width:280px}
.stat{display:flex;align-items:center;gap:14px;padding:16px 18px}
.stat .ico{flex:none;width:46px;height:46px;border-radius:12px;display:flex;align-items:center;justify-content:center}
.stat span{display:block;color:#5c678a;font-size:.8rem;margin-bottom:2px}
.stat b{display:block;font-size:1.6rem;line-height:1.1;font-weight:800}
.res{display:grid;grid-template-columns:1fr 1.35fr;gap:0;align-items:start}
.res .l{padding-right:28px}
.res .r{padding-left:28px;border-left:1px solid #eef0f8}
@media(max-width:900px){.res{grid-template-columns:1fr}.res .l{padding:0 0 16px}.res .r{padding:16px 0 0;border:0;border-top:1px solid #eef0f8}.hero{flex-direction:column;align-items:flex-start}.hero img{width:60%}}
.sub{color:#5c678a;font-size:.82rem;margin:-4px 0 10px}.heat{display:grid;grid-template-columns:56px repeat(15,1fr);gap:4px;font-size:.7rem;text-align:center;margin-bottom:8px}
.heat b{text-align:left}.heat i{height:24px;border-radius:5px}
</style>""", unsafe_allow_html=True)

@st.cache_resource
def load_model():
    return joblib.load("model.joblib")

@st.cache_data
def load_profile():
    try:
        from pipeline_data import build_table
        t = build_table("data/combined_Room1.csv")
        return t.groupby(["day_of_week", "hour"]).y.mean().unstack().reindex(columns=range(7, 22)).fillna(0)
    except Exception:
        return None

B = load_model(); model, FEATS, REF = B["model"], B["features"], B["ref"]
PROFILE = load_profile()
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat"]
LABEL = {"hour": "jam yang dipilih", "day_of_week": "hari", "used_prev_hour": "status pemakaian jam sebelumnya",
         "peak_prev_hour": "jumlah orang jam sebelumnya", "hours_used_today": "jam terpakai hari ini",
         "same_slot_last_week": "pemakaian jam sama minggu lalu", "prev_day_used_hours": "aktivitas hari kerja sebelumnya",
         "wifi_prev_1h": "perangkat WiFi jam sebelumnya", "wifi_trend": "perubahan WiFi", "co2_prev_1h": "CO2 jam sebelumnya",
         "light_prev_1h": "energi lampu jam sebelumnya"}

DEFAULTS = dict(hour=9, day="Senin", used_prev=False, peak=3, hrs=0, lw="Tidak tahu", unk=True, pdh=5)
for k, v in DEFAULTS.items(): st.session_state.setdefault(k, v)
PRESETS = {"Pagi sepi": dict(hour=8, day="Jumat", used_prev=False, peak=3, hrs=0, lw="Tidak", unk=True, pdh=5),
           "Siang ramai": dict(hour=13, day="Selasa", used_prev=True, peak=12, hrs=3, lw="Ya", unk=False, pdh=8),
           "Sore mulai sepi": dict(hour=17, day="Kamis", used_prev=True, peak=2, hrs=5, lw="Tidak", unk=False, pdh=3)}
def apply_preset(vals):
    for k, v in vals.items(): st.session_state[k] = v

# pertahankan isian saat berpindah menu
st.session_state.setdefault("batas", (0.30, 0.70))
for k in [*DEFAULTS, "batas", "wifi", "wtrend", "co2", "lamp"]:
    if k in st.session_state: st.session_state[k] = st.session_state[k]

import base64
def svg(body, vb, style):
    d = base64.b64encode(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{body}</svg>'.encode()).decode()
    return f'<img src="data:image/svg+xml;base64,{d}" style="{style}" alt="">'

def rect(x, y, w, h, c, r=3):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'

# ilustrasi ruang kelas: papan, jam, jendela, meja
ROOM = (rect(8,12,128,70,"#fff",8) + '<path d="M22 62 46 46 66 54 96 30 122 38" fill="none" stroke="#3d52e0" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        + rect(176,8,66,62,"#8fb4ff",6) + rect(207,8,4,62,"#fff",0) + rect(176,37,66,4,"#fff",0)
        + '<circle cx="155" cy="26" r="13" fill="#fff" stroke="#14214a" stroke-width="3"/><path d="M155 18v8h6" fill="none" stroke="#14214a" stroke-width="2.5"/>'
        + "".join(rect(x,88,58,9,"#f0a35e") + rect(x+7,97,5,25,"#14214a",1) + rect(x+46,97,5,25,"#14214a",1) + rect(x+16,72,26,16,"#3d52e0") for x in (16,96,176)))
ART = {0: ("#14214a", '<circle cx="100" cy="62" r="24" fill="#ffc247"/>' + rect(0,62,200,30,"#14214a",0) + rect(40,62,120,4,"#8fb4ff") + rect(60,72,80,4,"#3d52e0")),
       1: ("#e5dcff", "".join('<circle cx="%d" cy="34" r="11" fill="%s"/>' % (x,c) + rect(x-17,48,34,30,c,14) for x,c in ((55,"#3d52e0"),(100,"#ff7a7a"),(145,"#1a9e78")))),
       2: ("#ffb36b", "".join(rect(x,80-h,30,h,"#14214a") + rect(x+8,88-h,6,7,"#ffe08a",1) for x,h in ((35,40),(72,62),(109,48),(146,30))))}
ICONS = {"peluang": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/>',
         "rata": '<path d="M5 20V11M12 20V4M19 20v-6"/>', "puncak": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l4 2"/>'}
def stat(col, key, bg, fg, label, val):
    ic = svg(f'<g fill="none" stroke="{fg}" stroke-width="2.2" stroke-linecap="round">{ICONS[key]}</g>', "0 0 24 24", "width:22px")
    with col:
        box(f'<div class="ico" style="background:{bg}">{ic}</div><div><span>{label}</span><b>{val}</b></div>', "stat")

def box(body, cls=""):
    st.markdown(f'<div class="box {cls}">{body}</div>', unsafe_allow_html=True)

MENU = {"Dashboard": "dashboard", "Pola Ruang": "bar_chart", "Hasil Model": "analytics", "Pengaturan": "settings"}
st.session_state.setdefault("page", "Dashboard")
page = st.session_state.page
with st.sidebar:
    st.markdown('<div class="brand">RuangPintar</div>', unsafe_allow_html=True)
    for name, icon in MENU.items():
        st.button(name, key=f"nav_{icon}", icon=f":material/{icon}:", use_container_width=True,
                  type="primary" if name == page else "secondary",
                  on_click=st.session_state.__setitem__, args=("page", name))

lo, hi = st.session_state.batas

def make_x(d):
    used = d["used_prev"]
    return {"hour": float(d["hour"]), "day_of_week": float(HARI.index(d["day"])), "used_prev_hour": float(used),
            "peak_prev_hour": float(d["peak"]) if used else 0.0, "hours_used_today": float(d["hrs"]),
            "same_slot_last_week": {"Ya": 1.0, "Tidak": 0.0, "Tidak tahu": np.nan}[d["lw"]],
            "prev_day_used_hours": np.nan if d["unk"] else float(d["pdh"]),
            "wifi_prev_1h": st.session_state.get("wifi", 0.0), "wifi_trend": st.session_state.get("wtrend", 0.0),
            "co2_prev_1h": st.session_state.get("co2", 430.0), "light_prev_1h": st.session_state.get("lamp", 0.0)}

def predict(d):
    row = pd.DataFrame([make_x(d)])[FEATS]
    return row, float(model.predict_proba(row)[0, 1])

if page.endswith("Pola Ruang"):
    st.subheader("Pola penggunaan ruang")
    cols = st.columns(2)
    for i, f in enumerate(sorted(Path("outputs").glob("eda_*.png"))):
        with cols[i % 2].container(border=True, key=f"card_eda{i}"): st.image(str(f))
elif page.endswith("Hasil Model"):
    st.subheader("Hasil evaluasi model")
    for name, title in [("hasil_model", "Perbandingan model"), ("permutation_importance", "Pentingnya fitur"), ("error_by_hour", "Kesalahan per jam")]:
        with st.container(border=True, key=f"card_{name}"):
            st.markdown(f"**{title}**"); st.dataframe(pd.read_csv(f"outputs/{name}.csv"), hide_index=True)
    with st.container(border=True, key="card_uji"): st.image("outputs/uji_harian.png")
elif page.endswith("Pengaturan"):
    st.subheader("Pengaturan")
    with st.container(border=True, key="card_set"):
        st.slider("Batas rekomendasi (peluang dipakai)", 0.05, 0.95, step=0.05, key="batas")
        st.write("Di bawah batas kiri: kemungkinan kosong. Di atas batas kanan: siapkan ruang. Di antaranya: belum pasti.")
else:
    main, side = st.columns([3, 1.15], gap="medium")
    with main:
        now = {k: st.session_state[k] for k in DEFAULTS}
        row, p = predict(now)

        # Revisi: beri tahu pengguna jika sebagian data historis tidak tersedia.
        if now["unk"] or now["lw"] == "Tidak tahu":
            st.info(
                "Beberapa data historis tidak diketahui. Hasil prediksi tetap "
                "dapat digunakan sebagai bahan pertimbangan, tetapi perhatikan "
                "keterbatasan data yang tersedia."
            )

        day = PROFILE.loc[HARI.index(now["day"])] if PROFILE is not None else None
        box('<div class="txt"><h1>Prediksi penggunaan ruang</h1><p>Cek apakah ruang akan dipakai, sebelum jam mulai.</p></div>' + svg(ROOM, "0 0 250 125", ""), "hero")
        b, c, d = st.columns(3)
        stat(b, "peluang", "#e4e8ff", "#3d52e0", f'Peluang {now["hour"]:02d}:00', f"{p:.0%}")
        stat(c, "rata", "#dcf5ec", "#1a9e78", f'Rata-rata {now["day"]}', "-" if day is None else f"{day.mean():.0%}")
        stat(d, "puncak", "#ffeeda", "#d97706", "Puncak per jam", "-" if day is None else f"{day.max():.0%}")

        if p >= hi:   col, title, text = "#1a9e78", "Siapkan ruang", "Kemungkinan besar dipakai. Pastikan ruang siap sebelum jam mulai."
        elif p <= lo: col, title, text = "#3d52e0", "Kemungkinan kosong", "Ruang bisa dipinjamkan; AC dan lampu bisa tetap mati."
        else:         col, title, text = "#d97706", "Belum pasti", "Pantau menjelang jam mulai atau konfirmasi ke penjadwal."

        contrib = []
        for f in FEATS:
            alt = row.copy(); alt[f] = REF[f]
            contrib.append((f, p - float(model.predict_proba(alt)[0, 1])))
        items = "".join(f'<div class="row"><span>{html.escape(LABEL[f].capitalize())}</span><b style="color:{"#1a9e78" if v > 0 else "#d14343"}">{v*100:+.0f} poin</b></div>'
                        for f, v in sorted(contrib, key=lambda t: -abs(t[1]))[:4] if abs(v) >= 0.01)
        # Revisi 2 (umpan balik Penguji 2): peluang dan faktor utama ditampilkan di dalam kotak rekomendasi.
        top2 = [LABEL[f] for f, v in sorted(contrib, key=lambda t: -abs(t[1]))[:2] if abs(v) >= 0.01]
        alasan = " dan ".join(top2).lower() if top2 else "tidak ada faktor yang menonjol"
        box(f'<div class="res"><div class="l"><div class="sec">Hasil prediksi</div>'
            f'<div class="donut" style="background:conic-gradient({col} {p*360:.0f}deg,#e8ebf7 0)"><div>{p:.0%}</div></div>'
            f'<div class="rec" style="background:{col}18"><b style="color:{col}">{title}</b><br>{text}<br><small>Peluang {p:.0%} · faktor utama: {html.escape(alasan)}</small></div></div>'
            f'<div class="r"><div class="sec">Mengapa hasilnya begini?</div><div class="sub">Pengaruh tiap faktor terhadap peluang</div>'
            + (items or "Tidak ada faktor yang menonjol.") + '</div></div>')

    with side:
        if PROFILE is not None:
            idx = HARI.index(st.session_state.day)
            prof = PROFILE.loc[idx] if idx in PROFILE.index else pd.Series(0.0, index=range(7, 22))
            top = max(float(prof.max()), 0.01)
            bars = "".join(f'<div class="col"><div class="b" style="height:{max(v/top,.04)*82:.0f}%;background:{"#3d52e0" if h == st.session_state.hour else "#cdd3f5"}"></div>{h}</div>' for h, v in prof.items())
            box(f'<div class="sec">Pola hari {st.session_state.day}</div><div class="hist">{bars}</div>')
            nxt = "".join(f'<div class="row"><span>{h:02d}:00</span><b>{prof[h]:.0%}</b></div>' for h in range(st.session_state.hour + 1, min(st.session_state.hour + 4, 22)))
            box('<div class="sec">Jam berikutnya</div><small>Proporsi terpakai pada data historis</small>' + (nxt or "<p>Sudah jam terakhir.</p>"))
        box(f'<div class="sec">Info model</div><div class="row"><span>Algoritma</span><b>{html.escape(str(B["algo"]))}</b></div><div class="row"><span>Desain</span><b>{html.escape(str(B["design"]))}</b></div>')


    st.markdown('<div class="sec">Contoh cepat</div>', unsafe_allow_html=True)
    for i, (col, (name, vals)) in enumerate(zip(st.columns(3), PRESETS.items())):
        q = predict(vals)[1]
        with col.container(border=True, key=f"card_p{i}"):
            bg, art = ART[i]
            st.markdown(f'<div style="background:{bg};border-radius:12px;overflow:hidden">{svg(art, "0 0 200 90", "width:100%;height:92px")}</div>', unsafe_allow_html=True)
            st.markdown(f'<b>{name}</b><br><small>{vals["day"]}, {vals["hour"]:02d}:00, peluang {q:.0%}</small><div class="track" style="margin:10px 0 4px"><i style="width:{q*100:.0f}%"></i></div>', unsafe_allow_html=True)
            st.button("Pakai contoh", key=f"pre{i}", on_click=apply_preset, args=(vals,), use_container_width=True)

    with st.container(border=True, key="card_input"):
        st.markdown('<div class="sec">Kondisi ruang</div>', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3, gap="large")
        c1.select_slider("Jam yang diprediksi", list(range(7, 22)), key="hour", format_func=lambda h: f"{h:02d}:00")
        c1.selectbox("Hari", HARI, key="day")
        c1.selectbox("Jam sama minggu lalu dipakai?", ["Ya", "Tidak", "Tidak tahu"], key="lw")
        c2.toggle("Dipakai pada jam sebelumnya", key="used_prev")
        c2.number_input("Jumlah orang maksimum jam sebelumnya", 0, 60, key="peak", disabled=not st.session_state.used_prev)
        c2.number_input("Jam terpakai hari ini", 0, 15, key="hrs")
        c3.toggle("Aktivitas hari kerja sebelumnya tidak diketahui", key="unk")
        c3.number_input("Jam terpakai hari kerja sebelumnya", 0, 15, key="pdh", disabled=st.session_state.unk)
        if "wifi_prev_1h" in FEATS:
            w1, w2, w3, w4 = st.columns(4, gap="large")
            w1.number_input("Rata-rata perangkat WiFi", 0.0, 60.0, key="wifi")
            w2.number_input("Perubahan WiFi", -40.0, 40.0, key="wtrend")
            w3.number_input("CO2 dalam ruang", 300.0, 1500.0, 430.0, key="co2")
            w4.number_input("Energi lampu", 0.0, 1.0, key="lamp")

    if PROFILE is not None:
        head = "".join(f"<span>{h}</span>" for h in range(7, 22))
        cells = "".join(f"<b>{HARI[int(n)]}</b>" + "".join(f'<i title="{v:.0%}" style="background:rgba(61,82,224,{.08 + .92 * v:.2f})"></i>' for v in r)
                        for n, r in PROFILE.iterrows())
        box(f'<div class="sec">Kepadatan mingguan</div><div class="heat"><b></b>{head}{cells}</div><small>Makin gelap, makin sering dipakai pada data historis.</small>')

st.caption("Keterbatasan: dilatih dari 29 hari data satu ruang (ROBOD Room 1, NUS, 2021). Alat bantu, bukan pengganti jadwal resmi.")
