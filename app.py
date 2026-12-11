"""Demo prediksi G_Ic propagation (DCB Mode I), MT5022 Kelompok 4.

Wizard 4 langkah: pilih data laminat (spesimen dan curing opsional), lalu lihat hasil dan grafik.
Contoh dari jurnal mengisi form dan membandingkan tebakan dengan nilai yang dilaporkan.
Semua angka hasil dibaca dari data/ dan outputs/ (hasil notebook).
"""
import base64
import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from gic_model import LABELS, TARGET, make_pipeline

HERE = Path(__file__).parent
FULL = "inti+tambahan"
INK, MUTED, FAINT, LINE, ACCENT, PANEL, BG = (
    "#14282d", "#4c6268", "#aec3c5", "#d5e1e2", "#b45309", "#eaf3f3", "#e7eeee")
PETROL, TEAL, SOFT = "#123c42", "#0f6e74", "#a9c6c8"
DOSE_COLS = ["kadar_wt_persen", "berat_areal_gsm", "tebal_film_um", "jarak_jahit_mm"]
DOSE_BY_TYPE = {
    "nanopengisi": "kadar_wt_persen",
    "veil/nanoserat polimer": "berat_areal_gsm",
    "pengubah matriks (karet/termoplastik)": "kadar_wt_persen",
    "film termoplastik": "tebal_film_um",
    "lapisan resin/adhesif": "tebal_film_um",
    "jahitan": "jarak_jahit_mm",
}
EXTRA = ["vf_persen", "suhu_curing_c", "waktu_curing_menit", "tebal_2h_mm", "lebar_b_mm", "a0_mm"]
STEPS = [
    ("Bahan", ["jenis_serat", "jenis_matriks", "arsitektur", "jenis_toughener"]),
    ("Proses dan uji", ["metode_manufaktur", "standar_uji", "metode_reduksi", "definisi_prop"]),
    ("Spesimen dan curing", EXTRA),
    ("Hasil prediksi", []),
]
REQUIRED = STEPS[0][1] + STEPS[1][1]
SHOW = {"NR": "Tidak dilaporkan", "tidak ada": "Tidak ada", "tidak jelas": "Tidak jelas"}


def num(x, digits=0):
    """Angka gaya Indonesia: titik ribuan, koma desimal."""
    return f"{x:,.{digits}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def persen(x):
    """Dibulatkan setengah ke atas, sama dengan angka di slide."""
    return f"{int(x * 100 + 0.5)}%"


def pretty(v):
    v = str(v)
    return SHOW.get(v, v[:1].upper() + v[1:])


st.set_page_config(page_title="Prediksi G_Ic | Kelompok 4", layout="centered")

LOGO = f"""<svg xmlns="http://www.w3.org/2000/svg" width="34" height="22" viewBox="0 0 34 22">
<path d="M2 3 C 10 4, 14 9, 18 10.4 L 32 10.4" fill="none" stroke="#f2a65a" stroke-width="2.6" stroke-linecap="round"/>
<path d="M2 19 C 10 18, 14 13, 18 11.6 L 32 11.6" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/></svg>"""

st.html(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap');
.stApp, .stApp p, .stApp label, .stApp input, .stApp button, .stApp h1, .stApp h2, .stApp h3,
[data-baseweb="select"] * {{ font-family: "IBM Plex Sans", "Segoe UI", system-ui, sans-serif; }}
.stApp {{ background: {BG}; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ max-width: 980px; padding-top: 3rem; padding-bottom: 3rem; }}
[data-testid="stElementToolbar"], [data-testid="stNumberInputStepUp"], [data-testid="stNumberInputStepDown"] {{ display: none; }}

/* kartu utama */
.st-key-card {{ background: #fff; border-radius: 18px; padding: 14px; border: 1px solid {LINE}; }}
.st-key-side {{ background: {PETROL}; border-radius: 12px; padding: 22px 16px 18px; min-height: 560px; }}
.st-key-main {{ padding: 18px 16px 6px 8px; min-height: 560px; display: flex; flex-direction: column; }}
.st-key-body {{ min-height: 452px; }}
.brand {{ display: flex; align-items: center; gap: 10px; margin: 0 0 26px 4px; }}
.side-title {{ font-size: 1.28rem; line-height: 1.3; color: #fff !important; font-weight: 500; margin: 0 0 22px 4px; }}

/* daftar langkah */
[class*="st-key-nav"] button {{ justify-content: flex-start; width: 100%; border: none; background: transparent;
  color: #d3e6e7; min-height: 44px; padding: 0 10px; border-radius: 8px; box-shadow: none; }}
[class*="st-key-nav"] button p {{ font-size: .92rem; }}
[class*="st-key-nav"] button > div {{ justify-content: flex-start; width: 100%; }}
[class*="st-key-nav"] button:hover:enabled {{ background: rgba(255,255,255,.09); color: #fff; }}
[class*="st-key-nav"] button:disabled {{ color: #86a9ad; background: transparent; cursor: not-allowed; }}
[class*="st-key-nav"] {{ margin-bottom: -10px; }}
/* form */
.stApp label p {{ color: {MUTED} !important; font-size: .84rem !important; }}
[data-baseweb="select"] > div, [data-testid="stNumberInputContainer"] {{ min-height: 44px; background: #fff; border-color: {FAINT}; }}
[data-baseweb="select"] {{ cursor: pointer; }}
.step-head {{ font-size: .84rem; color: {MUTED}; margin: 0 0 2px; }}
.step-name {{ font-size: 1.15rem; color: {INK}; font-weight: 600; margin: 0 0 14px; }}
.step-note {{ font-size: .86rem; color: {MUTED}; line-height: 1.5; margin: 0 0 8px; }}

/* tombol bawah */
.st-key-next button {{ background: {TEAL}; border-color: {TEAL}; color: #fff; min-height: 44px; padding: 0 16px; }}
.st-key-next button:hover:enabled {{ background: #0b565b; border-color: #0b565b; color: #fff; }}
.st-key-next button:disabled {{ background: {PANEL}; border-color: {LINE}; color: {MUTED}; cursor: not-allowed; }}
.st-key-back button, .st-key-reset button {{ min-height: 44px; border-color: {LINE}; color: {INK}; background: #fff; }}

.ex-title {{ font-size: .95rem; color: {INK}; font-weight: 600; margin: 22px 0 2px; }}
[class*="st-key-ex"] button {{ min-height: 44px; border-color: {FAINT}; color: {INK}; background: #fff; }}
[class*="st-key-ex"] button:hover {{ border-color: {TEAL}; color: {TEAL}; }}
.duo {{ display: flex; flex-wrap: wrap; gap: 14px 40px; margin: 6px 0 2px; }}
.duo .res-sub {{ margin: 0 0 4px; }}
.res-num.tebak {{ color: {ACCENT}; }}
.res-box a {{ color: {TEAL}; overflow-wrap: anywhere; }}
.need {{ font-size: .86rem; color: {MUTED}; margin: 6px 0 0; }}
.stApp button:focus-visible {{ outline: 2px solid {ACCENT}; outline-offset: 2px; }}
[class*="st-key-nav"] button:focus-visible {{ outline-color: #f2a65a; }}

/* hasil */
.res-box {{ background: {PANEL}; border-radius: 12px; padding: 18px 20px 20px; }}
.res-num {{ font-size: 2.8rem; font-weight: 600; color: {PETROL}; line-height: 1; font-variant-numeric: tabular-nums; }}
.res-num span {{ font-size: 1rem; color: {MUTED}; font-weight: 400; margin-left: 6px; }}
.res-sub {{ color: {MUTED}; font-size: .9rem; margin-top: 8px; }}
.res-sub b {{ color: {INK}; font-weight: 600; }}
.chips {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }}
.chip {{ font-size: .8rem; padding: 4px 10px; border-radius: 6px; background: #fff; color: {INK}; border: 1px solid {LINE}; }}
.chip.warn {{ background: #fdf1e3; border-color: #f0d3ad; color: #8a3f06; }}
.chart-title {{ font-size: 1.02rem; color: {INK}; font-weight: 600; margin: 30px 0 4px; }}
.chart-note {{ font-size: .86rem; color: {MUTED}; line-height: 1.5; margin: 0 0 6px; }}

@media (max-width: 640px) {{
  .block-container {{ padding-top: 1rem; }}
  .st-key-side, .st-key-main {{ min-height: 0; }}
}}
</style>""")
st.html("<script>document.documentElement.lang = 'id'</script>", unsafe_allow_javascript=True)


@alt.theme.register("kel4", enable=True)
def chart_theme():
    return alt.theme.ThemeConfig({"config": {
        "font": "IBM Plex Sans, Segoe UI, system-ui, sans-serif",
        "view": {"stroke": None},
        "locale": {"number": {"decimal": ",", "thousands": ".", "grouping": [3], "currency": ["", ""]}},
        "axis": {"labelColor": MUTED, "titleColor": MUTED, "gridColor": "#e8f0f0", "domainColor": FAINT,
                 "tickColor": FAINT, "labelFontSize": 12, "titleFontSize": 12.5, "titleFontWeight": 500, "titlePadding": 10},
    }})


def show(chart, height="content", desc=None):
    st.altair_chart(chart, width="stretch", height=height, theme=None, alt=desc)


@st.cache_data
def load():
    data = pd.read_csv(HERE / "data" / "data_bersih.csv")
    # Tebakan dari model yang tidak dilatih dengan jurnal baris itu (hasil notebook).
    oof = pd.read_csv(HERE / "outputs" / "prediksi_oof.csv", index_col="test_id")["prediksi_jm2"]
    data["tebakan_oof"] = data.test_id.map(oof)
    summary = json.loads((HERE / "outputs" / "ringkasan.json").read_text(encoding="utf-8"))
    return data, summary


@st.cache_resource
def train(name, feature_set, log_target):
    data, _ = load()
    return make_pipeline(name, feature_set, log_target).fit(data, data[TARGET])


try:
    data, S = load()
    config = S["model"]
    with st.spinner("Menyiapkan model..."):
        model = train(config["nama"], config["fitur"], config["log"])
        # Model kedua untuk isian spesimen dan curing; galatnya diambil dari tabel hasil notebook.
        model_full = train(config["nama"], FULL, config["log"])
        table = pd.read_csv(HERE / "outputs" / "metrik_model.csv", index_col="konfigurasi")
        mae_full = float(table.loc[S["model"]["label"].replace(f"| {config['fitur']} |", f"| {FULL} |"), "MAE_20ulang"])
except FileNotFoundError as error:
    st.error(f"File {Path(error.filename).name} belum ada. Jalankan semua sel tubes_gic_dcb.ipynb, lalu muat ulang.")
    st.stop()
except (KeyError, ValueError) as error:
    st.error(f"Data bersih tidak cocok dengan model ({error}). Jalankan ulang notebook, lalu muat ulang.")
    st.stop()

LAST = len(STEPS) - 1
st.session_state["step"] = min(st.session_state.get("step", 0), LAST)
ss = st.session_state
ss.setdefault("step", 0)
ss.setdefault("vals", {})
ss.setdefault("gen", 0)
ss.setdefault("example", None)
vals = ss.vals
by_id = data.set_index("test_id")
checked = by_id[by_id.terverifikasi & by_id.tebakan_oof.notna()]
off = (checked.tebakan_oof - checked[TARGET]).abs() / checked[TARGET]
typical = ((by_id.tebakan_oof - by_id[TARGET]).abs() / by_id[TARGET]).median()
EXAMPLES = {"Contoh tepat": off.idxmin(), "Contoh biasa": (off - typical).abs().idxmin(),
            # Nomor dua terjauh: yang paling jauh (nilai jurnal 26) terlalu ekstrem untuk contoh.
            "Contoh meleset jauh": off.nlargest(2).index[-1]}


def go(i):
    ss.step = max(0, min(LAST, i))


def reset():
    ss.vals = {}
    ss.step = 0
    ss.example = None
    # Kunci widget baru, supaya pilihan lama di layar tidak menimpa nilai awal.
    ss.gen += 1


def use_example(test_id):
    if test_id is None:
        return
    record = by_id.loc[test_id]
    filled = {c: str(record[c]) for c in REQUIRED}
    dose = DOSE_BY_TYPE.get(filled["jenis_toughener"])
    if dose and not pd.isna(record[dose]):
        filled[dose] = float(record[dose])
    ss.vals = dict(filled)
    ss.example = (test_id, filled)
    ss.gen += 1
    ss.step = LAST


def example_label(test_id):
    r = by_id.loc[test_id]
    return f"{test_id}: {r.jenis_serat}/{r.jenis_matriks}, {r.arsitektur}, jurnal {num(r[TARGET])} J/m²"


def build_row():
    row = {c: vals.get(c) for c in REQUIRED}
    for c in DOSE_COLS:
        row[c] = 0.0
    dose = DOSE_BY_TYPE.get(row["jenis_toughener"])
    if dose:
        v = vals.get(dose)
        row[dose] = np.nan if v is None else v
    for c in EXTRA:
        v = vals.get(c)
        row[c] = np.nan if v is None else v
    return row


def select(col):
    options = sorted(data[col].astype(str).unique())
    key = f"w{ss.gen}_{col}"
    if key not in ss:
        ss[key] = vals.get(col)
    vals[col] = st.selectbox(LABELS[col], options, index=None, placeholder="Pilih...", format_func=pretty, key=key)


def number(col):
    low, high = data[col].min(), data[col].max()
    key = f"w{ss.gen}_{col}"
    if key not in ss:
        ss[key] = vals.get(col)
    # value harus None: kalau diisi nilai lama, Streamlit tidak membiarkan isian dikosongkan.
    vals[col] = st.number_input(LABELS[col], min_value=0.0, value=None, placeholder="Opsional",
                                help=f"Rentang di data: {low:g} sampai {high:g}", key=key)


# Ambil nilai widget terbaru sebelum menghitung, supaya perkiraan tidak tertinggal satu langkah.
for key in list(ss.keys()):
    prefix = f"w{ss.gen}_"
    if key.startswith(prefix):
        vals[key[len(prefix):]] = ss[key]

def missing(step):
    return [c for c in STEPS[step][1] if c in REQUIRED and vals.get(c) is None]


# Langkah terjauh yang boleh dibuka.
reach = next((i for i in range(LAST) if missing(i)), LAST)
ss.step = min(ss.step, reach)
if ss.step == LAST:
    row = build_row()
    used_extra = [c for c in EXTRA if not pd.isna(row[c])]
    estimate = float((model_full if used_extra else model).predict(pd.DataFrame([row]))[0])
    mae_used = mae_full if used_extra else S["mae_model"]
    example = None
    if ss.example:
        test_id, filled = ss.example
        # Begitu satu isian diubah, perbandingan dengan jurnal tidak berlaku lagi.
        if {c: v for c, v in vals.items() if v is not None} == filled:
            example = by_id.loc[test_id]
            estimate, used_extra, mae_used = float(example.tebakan_oof), [], S["mae_model"]
        else:
            ss.example = None
    similar = data[(data.jenis_serat == row["jenis_serat"]) & (data.jenis_matriks == row["jenis_matriks"])
                   & (data.jenis_toughener == row["jenis_toughener"])]

with st.container(key="card"):
    side, main = st.columns([1, 2.35], gap="small")

    with side:
        with st.container(key="side"):
            st.html(f'<div class="brand"><img src="data:image/svg+xml;base64,{base64.b64encode(LOGO.encode()).decode()}" width="34" height="22" alt=""></div><p class="side-title">Prediksi ketangguhan<br>delaminasi G_Ic</p>')
            for i, (name, _) in enumerate(STEPS):
                icon = ":material/check:" if i < ss.step else (":material/arrow_right:" if i == ss.step else None)
                st.button(f"{i + 1}   {name}", key=f"nav{i}", on_click=go, args=(i,), icon=icon, width="stretch",
                          disabled=i > reach)

    with main:
        with st.container(key="main"):
            with st.container(key="body"):
                name, cols = STEPS[ss.step]
                if ss.step < LAST:
                    st.html(f'<p class="step-head">Langkah {ss.step + 1} dari {LAST}</p><p class="step-name">{name}</p>')

                if STEPS[ss.step][0] == "Bahan":
                    a, b = st.columns(2)
                    with a:
                        select("jenis_serat")
                        select("arsitektur")
                    with b:
                        select("jenis_matriks")
                        select("jenis_toughener")
                    dose = DOSE_BY_TYPE.get(vals.get("jenis_toughener"))
                    if dose:
                        number(dose)

                    st.html('<p class="ex-title">Atau coba data dari jurnal</p><p class="step-note">Form terisi sesuai '
                            'laporan jurnal, lalu tebakan dibandingkan dengan nilai aslinya.</p>')
                    for i, (column, (label, test_id)) in enumerate(zip(st.columns(len(EXAMPLES)), EXAMPLES.items())):
                        column.button(label, key=f"ex{i}", on_click=use_example, args=(test_id,), width="stretch")
                    pick = f"pick{ss.gen}"
                    st.selectbox(f"Hasil uji lain ({len(data)} pilihan)", data.test_id.tolist(), index=None,
                                 placeholder="Cari ID, serat, atau matriks...", format_func=example_label, key=pick,
                                 on_change=lambda: use_example(ss[pick]))

                elif STEPS[ss.step][0] == "Proses dan uji":
                    a, b = st.columns(2)
                    with a:
                        select("metode_manufaktur")
                        select("metode_reduksi")
                    with b:
                        select("standar_uji")
                        select("definisi_prop")

                elif ss.step < LAST:
                    st.html(f'<p class="step-note">Semua opsional, kosongkan kalau tidak tahu. Kalau ada yang diisi, '
                            f'dipakai model lengkap yang rata-rata meleset {num(mae_full)} J/m² '
                            f'(tanpa isian ini {num(S["mae_model"])} J/m²).</p>')
                    a, b = st.columns(2)
                    for i, c in enumerate(EXTRA):
                        with (a if i % 2 == 0 else b):
                            number(c)

                else:
                    journals = similar.doi.nunique()
                    outside = [LABELS[c] for c in EXTRA + DOSE_COLS
                               if isinstance(row[c], float) and not np.isnan(row[c]) and (c in EXTRA or row[c] != 0)
                               and not data[c].min() <= row[c] <= data[c].max()]
                    chips = [f'<span class="chip">{len(similar)} data serupa dari {journals} jurnal</span>']
                    if len(similar) < 5 or journals < 2:
                        chips = [f'<span class="chip warn">Data serupa sedikit: {len(similar)} dari {journals} jurnal</span>']
                    if outside:
                        chips.append(f'<span class="chip warn">Di luar rentang data: {", ".join(outside)}</span>')
                    chips.append(f'<span class="chip">Rata-rata meleset {num(mae_used)} J/m²</span>')
                    chips.append(f'<span class="chip">Data latih: {S["n_terverifikasi"]} baris terverifikasi, '
                                 f'{S["n_belum"]} belum</span>')

                    top = st.container()
                    with top:
                        if example is None:
                            st.html(
                                f'<div class="res-box"><p class="step-head">Perkiraan G_Ic propagation</p>'
                                f'<div class="res-num">{num(estimate)}<span>J/m²</span></div>'
                                f'<div class="res-sub">Rentang ½ sampai 2×: <b>{num(estimate / 2)}</b> sampai '
                                f'<b>{num(estimate * 2)}</b> J/m²</div>'
                                + (f'<div class="res-sub">Dihitung dengan model lengkap karena ada isian spesimen atau curing. '
                                   f'Rata-rata melesetnya lebih besar daripada model utama.</div>' if used_extra else
                                   f'<div class="res-sub">Saat diuji, {persen(S["dalam_2x"])} hasil asli jatuh di rentang '
                                   f'½ sampai 2× tebakannya.</div>')
                                + f'<div class="chips">{"".join(chips)}</div></div>')
                        else:
                            actual = float(example[TARGET])
                            gap_value = estimate - actual
                            side_word = "terlalu tinggi" if gap_value > 0 else "terlalu rendah"
                            ratio = estimate / actual
                            size = (f"{num(ratio, 1)} kali nilai jurnal" if ratio >= 2
                                    else f"{persen(abs(gap_value) / actual)} dari nilai jurnal")
                            source = str(example.doi)
                            url = source if source.startswith("http") else f"https://doi.org/{source}"
                            st.html(
                                f'<div class="res-box"><p class="step-head">Perbandingan dengan jurnal, hasil uji {ss.example[0]}</p>'
                                f'<div class="duo"><div><p class="res-sub">Nilai di jurnal</p>'
                                f'<div class="res-num">{num(actual)}<span>J/m²</span></div></div>'
                                f'<div><p class="res-sub">Tebakan model</p>'
                                f'<div class="res-num tebak">{num(estimate)}<span>J/m²</span></div></div></div>'
                                f'<div class="res-sub">Tebakan <b>{side_word} {num(abs(gap_value))} J/m²</b> '
                                f'({"tebakannya " if ratio >= 2 else ""}{size}).</div>'
                                f'<div class="res-sub">Tebakan ini dari model yang dilatih tanpa data jurnal tersebut.</div>'
                                f'<div class="res-sub">Sumber: <a href="{url}" target="_blank" rel="noopener">{source}</a></div></div>')
                    # Skala linear yang sama untuk kedua grafik, supaya posisinya bisa dibandingkan.
                    x_max = int(np.ceil(max(data[TARGET].max(), estimate * 2) / 500) * 500)
                    x_ticks = list(range(0, x_max + 1, 500 if x_max <= 3500 else 1000))

                    def x_axis(field):
                        return alt.X(f"{field}:Q", scale=alt.Scale(domain=[0, x_max], nice=False),
                                     axis=alt.Axis(values=x_ticks, format=",.0f", grid=False, labelOverlap="greedy", labelSeparation=8),
                                     title="G_Ic propagation (J/m²)")

                    band = alt.Chart(pd.DataFrame({"bawah": [estimate / 2], "atas": [estimate * 2]})).mark_rect(
                        color=ACCENT, opacity=0.09).encode(x=x_axis("bawah"), x2="atas:Q",
                                                           y=alt.value(0), y2=alt.value({"expr": "height"}))
                    line = alt.Chart(pd.DataFrame({"nilai": [estimate]})).mark_rule(
                        color=ACCENT, strokeWidth=2.5).encode(
                        x=x_axis("nilai"), tooltip=[alt.Tooltip("nilai:Q", title="Perkiraan (J/m²)", format=",.0f")])
                    on_right = estimate > 0.75 * x_max
                    def tag(value, text, color, right, y):
                        base = alt.Chart(pd.DataFrame({"nilai": [value], "teks": [text]}))
                        style = dict(fontSize=12, fontWeight=600, baseline="bottom",
                                     align="right" if right else "left", dx=-5 if right else 5)
                        # Tepi putih di bawah teks supaya garis tidak memotong angkanya.
                        return [layer.encode(x=x_axis("nilai"), text="teks:N", y=alt.value(y)) for layer in
                                (base.mark_text(color="#fff", stroke="#fff", strokeWidth=4, **style),
                                 base.mark_text(color=color, **style))]

                    label = tag(estimate, f"Perkiraan {num(estimate)}", "#8a3f06", on_right, 12)

                    marks, labels = [], []
                    if example is not None:
                        point = pd.DataFrame({"nilai": [actual]})
                        marks = [alt.Chart(point).mark_rule(color="#fff", strokeWidth=5.5).encode(x=x_axis("nilai")),
                                 alt.Chart(point).mark_rule(color=INK, strokeWidth=2.5, strokeDash=[5, 4]).encode(
                                     x=x_axis("nilai"), tooltip=[alt.Tooltip("nilai:Q", title="Jurnal (J/m²)", format=",.0f")])]
                        labels = tag(actual, f"Jurnal {num(actual)}", INK, actual > 0.75 * x_max, 28)
                    journal_note = " Garis gelap putus-putus nilai di jurnal." if example is not None else ""

                    # Grafik 1: histogram semua data, data serupa ditumpuk di bawah
                    edges = np.arange(0, x_max + 1, 250)
                    near = np.histogram(data.loc[similar.index, TARGET], bins=edges)[0]
                    rest = np.histogram(data.drop(similar.index)[TARGET], bins=edges)[0]
                    bars = []
                    for lo, hi, a, b in zip(edges[:-1], edges[1:], near, rest):
                        span = f"{num(lo)} sampai {num(hi)}"
                        bars += [{"lo": lo, "hi": hi, "dasar": 0, "puncak": a, "n": a, "kisaran": span, "kelompok": "Data serupa"},
                                 {"lo": lo, "hi": hi, "dasar": a, "puncak": a + b, "n": b, "kisaran": span, "kelompok": "Data lain"}]
                    bars = pd.DataFrame(bars).query("n > 0")
                    y_top = float((near + rest).max()) * 1.2
                    hist = alt.Chart(bars).mark_rect(stroke="#fff", strokeWidth=1).encode(
                        x=x_axis("lo"), x2="hi:Q",
                        y=alt.Y("dasar:Q", scale=alt.Scale(domain=[0, y_top], nice=False),
                                axis=alt.Axis(tickMinStep=1, grid=True), title="Jumlah hasil uji"),
                        y2="puncak:Q",
                        color=alt.Color("kelompok:N", scale=alt.Scale(domain=["Data serupa", "Data lain"], range=[TEAL, SOFT]),
                                        legend=alt.Legend(orient="top", title=None, symbolType="square",
                                                          labelColor=INK, labelFontSize=12)),
                        tooltip=[alt.Tooltip("kisaran:N", title="G_Ic (J/m²)"), alt.Tooltip("kelompok:N", title="Kelompok"),
                                 alt.Tooltip("n:Q", title="Jumlah")])

                    st.html(f'<p class="chart-title">Di mana posisi perkiraan ini?</p>'
                            f'<p class="chart-note">Sebaran {len(data)} hasil uji dari jurnal. Makin tinggi batang, makin banyak '
                            f'hasil di kisaran itu. Garis jingga perkiraan model, bidang jingga muda rentang ½ sampai 2×.{journal_note}</p>')
                    # Tepi putih supaya garis jingga tetap terlihat di atas batang teal.
                    halo = alt.Chart(pd.DataFrame({"nilai": [estimate]})).mark_rule(color="#fff", strokeWidth=5.5).encode(x=x_axis("nilai"))
                    show(alt.layer(band, hist, *marks[:1], halo, line, *marks[1:], *label, *labels).properties(height=230),
                         desc=f"Histogram {len(data)} hasil uji jurnal, perkiraan {num(estimate)} J/m²")

                    # Grafik 2: rentang hasil data serupa di tiap jurnal
                    # Mode contoh hanya satu grafik: data serupanya bisa berasal dari jurnal contoh itu sendiri.
                    if example is not None:
                        pass
                    elif len(similar):
                        sim = similar[["source_id", "test_id", "toughener_asli", TARGET, "doi"]].copy()
                        ranges = sim.groupby("source_id")[TARGET].agg(["min", "max", "median"]).reset_index()
                        order = ranges.sort_values("median").source_id.tolist()
                        low, high = sim[TARGET].min(), sim[TARGET].max()
                        spread = f"Nilainya {num(low)} sampai {num(high)} J/m²" if high > low else f"Nilainya {num(low)} J/m²"
                        if high >= 2 * low:
                            spread += ", jadi laminat yang mirip pun hasilnya bisa jauh berbeda"
                        st.html(f'<p class="chart-title">Seberapa beda hasil laminat yang serupa?</p>'
                                f'<p class="chart-note">Serupa berarti serat, matriks, dan toughener sama (proses dan cara uji '
                                f'bisa beda). Tiap baris satu jurnal, tiap titik satu hasil uji. {spread}.</p>')
                        y_src = alt.Y("source_id:N", sort=order, title="Jurnal (kode sumber)",
                                      axis=alt.Axis(grid=True, ticks=False))
                        spans = alt.Chart(ranges).mark_rule(color=SOFT, strokeWidth=4).encode(
                            x=x_axis("min"), x2="max:Q", y=y_src)
                        dots = alt.Chart(sim).mark_circle(size=80, color=TEAL, opacity=1, stroke="#fff", strokeWidth=1).encode(
                            x=x_axis(TARGET), y=y_src,
                            tooltip=[alt.Tooltip("test_id", title="ID"), alt.Tooltip("toughener_asli", title="Toughener"),
                                     alt.Tooltip(f"{TARGET}:Q", title="J/m²", format=",.0f"), alt.Tooltip("doi", title="DOI")])
                        show(alt.layer(band, spans, line, dots, *label).properties(height=max(180, 22 * len(order) + 60),
                                                                             padding={"top": 8}),
                             desc=f"{len(sim)} hasil uji serupa dari {len(order)} jurnal dibanding perkiraan")
                    else:
                        st.html('<p class="res-sub">Belum ada data dengan serat, matriks, dan toughener ini.</p>')

            if ss.step < LAST and missing(ss.step):
                st.html(f'<p class="need">Pilih {len(missing(ss.step))} isian lagi untuk lanjut.</p>')
            else:
                st.write("")
            left, gap, b1, b2 = st.columns([1.6, 1.4, 1, 1.15], vertical_alignment="center")
            with left:
                st.button("Mulai ulang", key="reset", on_click=reset, icon=":material/restart_alt:")
            with (b2 if ss.step == LAST else b1):
                if ss.step > 0:
                    st.button("Kembali", key="back", on_click=go, args=(ss.step - 1,),
                              icon=":material/chevron_left:", width="stretch")
            with b2:
                if ss.step < LAST:
                    st.button("Lihat hasil" if ss.step == LAST - 1 else "Lanjut", key="next", on_click=go, args=(ss.step + 1,),
                              icon=":material/chevron_right:", icon_position="right", width="stretch",
                              disabled=bool(missing(ss.step)))

# Langkah yang sudah lewat berteks putih, langkah aktif diberi latar.
st.html("<style>" + "".join(
    f".st-key-nav{i} button {{ color: #fff !important; }}" for i in range(ss.step)) +
    f".st-key-nav{ss.step} button {{ background: #1f5a62 !important; color: #fff !important; font-weight: 600; }}"
    "</style>")
