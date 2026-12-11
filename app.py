import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from datetime import datetime
import random

st.set_page_config(
    page_title="SPAB Indonesia | Safe School Dashboard",
    page_icon="🏫",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- 1. BAHASA (INDONESIA, ENGLISH, 日本語) ----------
with st.sidebar:
    st.markdown("### 🌐 Language / Bahasa / 言語")
    lang = st.radio(
        "Pilih Bahasa",
        ["Indonesia", "English", "日本語"],
        horizontal=True,
        label_visibility="collapsed"
    )
    dark = st.toggle(
        "🌙 Mode Gelap / Dark / ダーク" if lang == "Indonesia" else (
            "🌙 Dark Mode" if lang == "English" else "🌙 ダークモード"
        ),
        value=False
    )
    st.divider()

def tr(id_text, en_text, ja_text):
    if lang == "Indonesia":
        return id_text
    elif lang == "English":
        return en_text
    return ja_text

# ---------- 2. TEMA MERAH & PUTIH (SHAPE HITAM -> MERAH TUA, TEKS TERANG DI GELAP, HITAM DI TERANG) ----------
if dark:
    # Mode Gelap: Dominan Merah Tua Pekat & Putih Terang (Zero black shapes/text)
    BG = "#1A0406"          # Latar utama merah tua sangat pekat
    PANEL = "#2B070B"       # Panel/sidebar merah tua
    CARD_ALT = "#3B0A10"    # Kartu/elemen merah tua
    DARK_RED_SHAPE = "#6B0912"  # Pengganti shape berwarna hitam -> merah tua
    TEXT = "#FFFFFF"        # Tulisan terang di latar gelap
    MUTED = "#FFE4E8"
    BORDER = "#9E111E"
    RED = "#E60012"
    RED2 = "#9E000D"
    PLOT = "plotly_dark"
else:
    # Mode Terang: Dominan Putih & Merah Tua/Terang, Teks Hitam (#111111)
    BG = "#FFFFFF"
    PANEL = "#FFF7F8"
    CARD_ALT = "#FFFFFF"
    DARK_RED_SHAPE = "#7A0B15"  # Pengganti shape berwarna hitam -> merah tua
    TEXT = "#111111"        # Tulisan hitam pada layar terang
    MUTED = "#2B2B2B"
    BORDER = "#E8A8B0"
    RED = "#D90012"
    RED2 = "#8E000C"
    PLOT = "plotly_white"

st.markdown(f"""
<style>
:root {{ color-scheme: {'dark' if dark else 'light'}; }}

/* Latar belakang utama & header */
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"],
[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"] {{
  background: {BG} !important;
  color: {TEXT} !important;
  font-family: 'Inter', 'Segoe UI', 'Hiragino Sans', sans-serif;
}}

/* Semua teks di area utama */
[data-testid="stAppViewContainer"] p,
[data-testid="stAppViewContainer"] span,
[data-testid="stAppViewContainer"] label,
[data-testid="stAppViewContainer"] li,
[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3,
[data-testid="stAppViewContainer"] h4,
[data-testid="stAppViewContainer"] h5,
[data-testid="stAppViewContainer"] h6,
[data-testid="stAppViewContainer"] small,
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"],
[data-testid="stAppViewContainer"] [data-testid="stWidgetLabel"],
[data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"] {{
  color: {TEXT} !important;
}}

/* Sidebar: Latar Merah Tua, Teks Terang saat Gelap & Hitam saat Terang */
[data-testid="stSidebar"], [data-testid="stSidebar"] > div, [data-testid="stSidebarContent"] {{
  background: {PANEL} !important;
  border-right: 3px solid {DARK_RED_SHAPE} !important;
}}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] div,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] h4,
[data-testid="stSidebar"] small,
[data-testid="stSidebar"] li,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stWidgetLabel"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] *,
[data-testid="stSidebar"] [data-baseweb="select"] * {{
  color: {TEXT} !important;
}}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {{
  background: {CARD_ALT} !important;
  border: 2px dashed {DARK_RED_SHAPE} !important;
  border-radius: 12px !important;
}}
[data-testid="stSidebar"] svg {{
  fill: {TEXT} !important;
  color: {TEXT} !important;
}}

/* Dropdown & Popover */
ul[data-baseweb="menu"], div[data-baseweb="popover"], div[data-baseweb="popover"] > div {{
  background: {CARD_ALT} !important;
  border: 1.5px solid {DARK_RED_SHAPE} !important;
}}
ul[data-baseweb="menu"] li, ul[data-baseweb="menu"] div, ul[data-baseweb="menu"] span {{
  color: {TEXT} !important;
  background: {CARD_ALT} !important;
}}
ul[data-baseweb="menu"] li:hover {{
  background: {RED} !important;
  color: #FFFFFF !important;
}}

/* Metric Cards (shape merah tua, bukan hitam) */
[data-testid="stMetric"] {{
  background: {CARD_ALT} !important;
  border: 1.5px solid {BORDER} !important;
  border-top: 5px solid {DARK_RED_SHAPE} !important;
  padding: 18px !important;
  border-radius: 14px !important;
  box-shadow: 0 6px 18px rgba(122, 11, 21, 0.14);
}}
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * {{
  color: {TEXT} !important;
  font-weight: 700 !important;
}}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {{
  color: {RED if not dark else "#FF5A67"} !important;
  font-weight: 900 !important;
}}

/* Input & Selectbox */
div[data-baseweb="select"] > div, .stTextInput input, .stNumberInput input,
.stTextArea textarea, [data-baseweb="base-input"] {{
  background: {CARD_ALT} !important;
  color: {TEXT} !important;
  border: 1.5px solid {DARK_RED_SHAPE} !important;
  border-radius: 10px !important;
}}

/* Tombol */
.stButton > button, .stDownloadButton > button {{
  background: linear-gradient(135deg, {RED}, {DARK_RED_SHAPE}) !important;
  color: #FFFFFF !important;
  border: 1px solid #FFFFFF !important;
  border-radius: 10px !important;
  font-weight: 700 !important;
  box-shadow: 0 4px 12px rgba(122, 11, 21, 0.25);
}}
.stButton > button *, .stDownloadButton > button * {{
  color: #FFFFFF !important;
}}

/* Expander & Dataframe */
[data-testid="stExpander"] {{
  background: {CARD_ALT} !important;
  border: 1.5px solid {DARK_RED_SHAPE} !important;
  border-radius: 12px !important;
}}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * {{
  color: {TEXT} !important;
}}
[data-testid="stDataFrame"], [data-testid="stTable"] {{
  background: {CARD_ALT} !important;
  border: 1.5px solid {DARK_RED_SHAPE} !important;
  border-radius: 12px !important;
}}

/* Hero Banner */
.hero {{
  background: linear-gradient(120deg, {DARK_RED_SHAPE} 0%, {RED} 62%, #FF4D5A 100%);
  color: #FFFFFF !important;
  padding: 28px 34px;
  border-radius: 18px;
  border: 2px solid #FFFFFF;
  box-shadow: 0 10px 26px rgba(122, 11, 21, 0.28);
  margin-bottom: 20px;
}}
.hero * {{ color: #FFFFFF !important; }}
.badge-white {{
  display: inline-block;
  background: #FFFFFF;
  color: {DARK_RED_SHAPE} !important;
  padding: 4px 12px;
  border-radius: 99px;
  font-size: 12px;
  font-weight: 900;
  letter-spacing: 0.8px;
}}

/* Shape Arena Game (Merah Tua & Putih, Tanpa Hitam) */
.arena-box {{
  background: {CARD_ALT};
  border: 2px solid {DARK_RED_SHAPE};
  border-radius: 16px;
  padding: 18px;
  margin: 12px 0;
  box-shadow: 0 6px 16px rgba(122, 11, 21, 0.12);
}}
.arena-box * {{
  color: {TEXT} !important;
}}

/* Tabs */
div[data-testid="stTabs"] button {{
  color: {TEXT} !important;
  font-weight: 700 !important;
}}
div[data-testid="stTabs"] button * {{
  color: {TEXT} !important;
}}
div[data-testid="stTabs"] button[aria-selected="true"] {{
  color: {RED if not dark else "#FF6B76"} !important;
  border-bottom: 3px solid {DARK_RED_SHAPE} !important;
  font-weight: 900 !important;
}}
div[data-testid="stTabs"] button[aria-selected="true"] * {{
  color: {RED if not dark else "#FF6B76"} !important;
}}
</style>
""", unsafe_allow_html=True)

# ---------- 3. DATA & DATASET BAWAAN 38 PROVINSI ----------
DATA = Path(__file__).parent / "spab_demo_indonesia.csv"

@st.cache_data
def load_demo():
    if DATA.exists():
        return pd.read_csv(DATA)
    sample_rows = [
        ("Aceh", "Sumatera", 420, "Gempa & Tsunami", 1, 78, 82, 75, 70, 76.3),
        ("Sumatera Utara", "Sumatera", 680, "Banjir & Longsor", 1, 72, 75, 68, 64, 69.8),
        ("Sumatera Barat", "Sumatera", 510, "Gempa & Tsunami", 1, 84, 86, 80, 79, 82.3),
        ("Riau", "Sumatera", 390, "Karhutla & Banjir", 0, 70, 72, 65, 60, 66.8),
        ("Jambi", "Sumatera", 290, "Banjir", 0, 68, 70, 64, 58, 65.0),
        ("Sumatera Selatan", "Sumatera", 460, "Karhutla & Banjir", 0, 71, 74, 69, 63, 69.3),
        ("Bengkulu", "Sumatera", 240, "Gempa & Tsunami", 1, 79, 80, 74, 72, 76.3),
        ("Lampung", "Sumatera", 430, "Gempa & Erupsi", 1, 75, 77, 71, 68, 72.8),
        ("Kepulauan Bangka Belitung", "Sumatera", 180, "Banjir Rob", 0, 74, 76, 70, 65, 71.3),
        ("Kepulauan Riau", "Sumatera", 210, "Cuaca Ekstrem", 0, 76, 78, 72, 67, 73.3),
        ("DKI Jakarta", "Jawa", 890, "Banjir & Gempa", 1, 91, 93, 89, 88, 90.3),
        ("Jawa Barat", "Jawa", 1450, "Gempa & Longsor", 1, 83, 85, 80, 78, 81.5),
        ("Jawa Tengah", "Jawa", 1320, "Erupsi & Banjir", 1, 85, 87, 82, 80, 83.5),
        ("DI Yogyakarta", "Jawa", 480, "Gempa & Erupsi", 1, 92, 94, 90, 91, 91.8),
        ("Jawa Timur", "Jawa", 1380, "Gempa & Erupsi", 1, 82, 84, 79, 77, 80.5),
        ("Banten", "Jawa", 520, "Gempa & Tsunami", 1, 77, 79, 73, 70, 74.8),
        ("Bali", "Bali & Nusa Tenggara", 410, "Gempa & Erupsi", 1, 88, 90, 85, 84, 86.8),
        ("Nusa Tenggara Barat", "Bali & Nusa Tenggara", 370, "Gempa & Kekeringan", 1, 80, 82, 76, 74, 78.0),
        ("Nusa Tenggara Timur", "Bali & Nusa Tenggara", 440, "Gempa & Siklon", 1, 73, 75, 69, 66, 70.8),
        ("Kalimantan Barat", "Kalimantan", 340, "Banjir & Karhutla", 0, 69, 71, 66, 61, 66.8),
        ("Kalimantan Tengah", "Kalimantan", 280, "Karhutla & Banjir", 0, 67, 69, 63, 59, 64.5),
        ("Kalimantan Selatan", "Kalimantan", 320, "Banjir", 0, 74, 76, 70, 67, 71.8),
        ("Kalimantan Timur", "Kalimantan", 360, "Banjir & Longsor", 0, 78, 80, 75, 72, 76.3),
        ("Kalimantan Utara", "Kalimantan", 150, "Banjir", 0, 70, 72, 66, 62, 67.5),
        ("Sulawesi Utara", "Sulawesi", 290, "Gempa & Erupsi", 1, 81, 83, 77, 75, 79.0),
        ("Sulawesi Tengah", "Sulawesi", 330, "Gempa & Likuifaksi", 1, 82, 84, 79, 78, 80.8),
        ("Sulawesi Selatan", "Sulawesi", 610, "Banjir & Longsor", 1, 80, 82, 76, 74, 78.0),
        ("Sulawesi Tenggara", "Sulawesi", 270, "Banjir & Gempa", 0, 72, 74, 68, 64, 69.5),
        ("Gorontalo", "Sulawesi", 170, "Banjir & Gempa", 0, 74, 75, 70, 66, 71.3),
        ("Sulawesi Barat", "Sulawesi", 190, "Gempa & Longsor", 1, 75, 77, 71, 68, 72.8),
        ("Maluku", "Maluku & Papua", 230, "Gempa & Tsunami", 1, 74, 76, 70, 67, 71.8),
        ("Maluku Utara", "Maluku & Papua", 210, "Gempa & Erupsi", 1, 75, 77, 71, 68, 72.8),
        ("Papua", "Maluku & Papua", 220, "Gempa & Banjir", 1, 66, 68, 62, 58, 63.5),
        ("Papua Barat", "Maluku & Papua", 160, "Gempa & Tsunami", 1, 68, 70, 64, 60, 65.5),
        ("Papua Selatan", "Maluku & Papua", 130, "Banjir", 0, 64, 66, 60, 55, 61.3),
        ("Papua Tengah", "Maluku & Papua", 140, "Longsor & Gempa", 1, 63, 65, 59, 54, 60.3),
        ("Papua Pegunungan", "Maluku & Papua", 120, "Longsor & Cuaca Ekstrem", 0, 62, 64, 58, 53, 59.3),
        ("Papua Barat Daya", "Maluku & Papua", 145, "Gempa & Banjir", 0, 67, 69, 63, 59, 64.5),
    ]
    return pd.DataFrame(sample_rows, columns=[
        "provinsi", "wilayah", "sekolah_terdata", "risiko_utama", "risiko_tinggi",
        "jalur_evakuasi_pct", "titik_kumpul_pct", "rambu_pct", "simulasi_pct", "skor_kesiapsiagaan"
    ])

demo = load_demo()

# ---------- 4. SIDEBAR FILTER ----------
st.sidebar.title(tr("⚙️ Filter & Kontrol", "⚙️ Filters & Controls", "⚙️ フィルターと設定"))

if "saved_views" not in st.session_state:
    st.session_state.saved_views = {}

uploaded = st.sidebar.file_uploader(
    tr("Unggah data SPAB (CSV)", "Upload SPAB data (CSV)", "SPABデータをアップロード (CSV)"),
    type=["csv"]
)
try:
    df = pd.read_csv(uploaded) if uploaded is not None else demo.copy()
except Exception as exc:
    st.error(f"CSV error: {exc}")
    st.stop()

if "provinsi" not in df.columns:
    st.error(tr("CSV wajib memiliki kolom 'provinsi'.", "CSV must contain a 'provinsi' column.", "CSVには 'provinsi' 列が必要です。"))
    st.stop()

defaults = {
    "wilayah": "Tidak diketahui", "sekolah_terdata": 0, "risiko_utama": "Belum diisi",
    "risiko_tinggi": 0, "jalur_evakuasi_pct": 0, "titik_kumpul_pct": 0,
    "rambu_pct": 0, "simulasi_pct": 0, "skor_kesiapsiagaan": 0
}
for col, val in defaults.items():
    if col not in df.columns:
        df[col] = val
for col in ["sekolah_terdata", "risiko_tinggi", "jalur_evakuasi_pct", "titik_kumpul_pct", "rambu_pct", "simulasi_pct", "skor_kesiapsiagaan"]:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

all_prov_label = tr("Seluruh Indonesia", "All Indonesia", "インドネシア全土")
all_reg_label = tr("Semua kawasan", "All regions", "全地域")

provinces = [all_prov_label] + sorted(df["provinsi"].dropna().astype(str).unique().tolist())
province = st.sidebar.selectbox(tr("Pilih Provinsi", "Select Province", "州を選択"), provinces)

regions = [all_reg_label] + sorted(df["wilayah"].dropna().astype(str).unique().tolist())
region = st.sidebar.selectbox(tr("Pilih Kawasan", "Select Region", "エリアを選択"), regions)

min_score = st.sidebar.slider(
    tr("Skor Kesiapsiagaan Minimum", "Minimum Preparedness Score", "最低防災準備スコア"),
    0, 100, 0
)

only_high_risk = st.sidebar.checkbox(
    tr("Hanya Indikator Risiko Tinggi", "High Risk Indicator Only", "高リスク指標のみ表示"),
    value=False
)

view = df.copy()
if province != all_prov_label:
    view = view[view["provinsi"].astype(str) == province]
if region != all_reg_label:
    view = view[view["wilayah"].astype(str) == region]
view = view[view["skor_kesiapsiagaan"] >= min_score]
if only_high_risk:
    view = view[view["risiko_tinggi"] >= 1]

st.sidebar.markdown("---")
st.sidebar.caption(f"🕒 {tr('Pembaruan Data', 'Last Sync', '最終更新')}: {datetime.now().strftime('%d %b %Y, %H:%M')}")

# ---------- 5. HERO HEADER ----------
st.markdown(f"""
<div class="hero">
  <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
    <span class="badge-white">🇮🇩 INDONESIA • SAFE SCHOOL SYSTEM • 学校防災</span>
    <span style="font-size:12px; font-weight:800;">SPAB NATIONAL MONITORING</span>
  </div>
  <h1 style="margin:12px 0 6px; font-size:36px; font-weight:900;">🏫 SPAB INDONESIA</h1>
  <div style="font-size:18px; font-weight:700;">
    {tr("Satuan Pendidikan Aman Bencana", "Safe School Disaster Preparedness", "災害に強い学校づくり (SPAB)")}
  </div>
  <div style="margin-top:8px; font-size:14px;">
    {tr("Pemantauan risiko bencana, peta satelit & Google Maps style, analitik lanjutan, dan 15 game edukasi SPAB.",
        "Disaster risk monitoring, satellite & Google Maps style maps, advanced analytics, and 15 SPAB educational games.",
        "災害リスク監視、衛星・Googleマップ風地図、高度分析、15種類のSPAB防災ゲーム。")}
  </div>
</div>
""", unsafe_allow_html=True)

tabs = st.tabs([
    tr("📊 Ringkasan", "📊 Overview", "📊 概要"),
    tr("🛰️ Peta Satelit & Maps", "🛰️ Satellite & Maps", "🛰️ 衛星・地図マップ"),
    tr("📈 Analisis", "📈 Analytics", "📈 分析"),
    tr("🏫 Data Provinsi", "🏫 Province Data", "🏫 州別データ"),
    tr("🎮 15 Game SPAB", "🎮 15 SPAB Games", "🎮 15種類の防災ゲーム"),
    tr("🧠 Analitik Lanjutan", "🧠 Advanced Analytics", "🧠 高度分析・予測"),
    tr("🧰 Workspace & Admin", "🧰 Workspace & Admin", "🧰 管理・ワークスペース"),
    tr("📘 Panduan", "📘 Guide", "📘 ガイド")
])

coords = {
    "Aceh": (4.7, 96.7), "Sumatera Utara": (2.2, 99.0), "Sumatera Barat": (-0.7, 100.5), "Riau": (0.5, 101.8),
    "Jambi": (-1.6, 103.6), "Sumatera Selatan": (-3.2, 104.2), "Bengkulu": (-3.8, 102.3), "Lampung": (-4.9, 105.0),
    "Kepulauan Bangka Belitung": (-2.2, 106.1), "Kepulauan Riau": (3.9, 108.2), "DKI Jakarta": (-6.2, 106.8),
    "Jawa Barat": (-6.9, 107.6), "Jawa Tengah": (-7.2, 110.1), "DI Yogyakarta": (-7.8, 110.4), "Jawa Timur": (-7.7, 112.5),
    "Banten": (-6.4, 106.1), "Bali": (-8.4, 115.2), "Nusa Tenggara Barat": (-8.6, 117.4),
    "Nusa Tenggara Timur": (-9.2, 123.5), "Kalimantan Barat": (0.0, 110.0), "Kalimantan Tengah": (-1.6, 113.5),
    "Kalimantan Selatan": (-3.0, 115.4), "Kalimantan Timur": (0.5, 116.4), "Kalimantan Utara": (3.0, 116.2),
    "Sulawesi Utara": (1.3, 124.9), "Sulawesi Tengah": (-1.4, 121.4), "Sulawesi Selatan": (-3.7, 119.9),
    "Sulawesi Tenggara": (-4.0, 122.0), "Gorontalo": (0.6, 123.0), "Sulawesi Barat": (-2.5, 119.3),
    "Maluku": (-3.2, 130.0), "Maluku Utara": (1.5, 127.8), "Papua": (-4.3, 138.5),
    "Papua Barat": (-1.3, 133.8), "Papua Selatan": (-7.5, 139.5), "Papua Tengah": (-3.5, 136.5),
    "Papua Pegunungan": (-4.0, 139.0), "Papua Barat Daya": (-0.8, 131.3)
}

def make_plot(fig, height=430):
    fig.update_layout(
        template=PLOT,
        height=height,
        margin=dict(l=12, r=12, t=48, b=12),
        paper_bgcolor=CARD_ALT,
        plot_bgcolor=CARD_ALT,
        font=dict(color=TEXT),
        title_font=dict(color=TEXT, size=16)
    )
    return fig

# ---------- TAB 0: RINGKASAN ----------
with tabs[0]:
    st.subheader(tr("Ringkasan Nasional Kesiapsiagaan SPAB", "National SPAB Preparedness Overview", "全国SPAB防災準備状況の概要"))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(tr("Provinsi Ditampilkan", "Provinces Shown", "表示州数"), f"{view.provinsi.nunique()}/38")
    c2.metric(tr("Sekolah Terdata*", "Schools Recorded*", "登録学校数*"), f"{int(view.sekolah_terdata.sum()):,}")
    c3.metric(tr("Skor Kesiapsiagaan*", "Preparedness Score*", "防災準備スコア*"), f"{view.skor_kesiapsiagaan.mean():.1f}/100" if len(view) else "0")
    c4.metric(tr("Cakupan Simulasi*", "Drill Coverage*", "避難訓練実施率*"), f"{view.simulasi_pct.mean():.1f}%" if len(view) else "0%")

    st.caption(tr(
        "*Angka mengikuti filter aktif. Data bawaan bersifat demonstrasi antarmuka.",
        "*Figures reflect active filters. Built-in values are interface demonstration data.",
        "*数値は現在のフィルターに基づきます。初期データはデモ用サンプルです。"
    ))

    left, right = st.columns([1.3, 1])
    with left:
        fig_bar = px.bar(
            view.sort_values("skor_kesiapsiagaan", ascending=True).tail(15),
            x="skor_kesiapsiagaan",
            y="provinsi",
            orientation="h",
            color="skor_kesiapsiagaan",
            color_continuous_scale=[[0, "#FFCDD2"], [0.5, "#E53935"], [1, DARK_RED_SHAPE]],
            title=tr("Peringkat Skor Kesiapsiagaan (Top 15)", "Preparedness Score Ranking (Top 15)", "防災準備スコアランキング (上位15州)")
        )
        fig_bar.update_coloraxes(showscale=False)
        st.plotly_chart(make_plot(fig_bar, 460), use_container_width=True)

    with right:
        risk = view.groupby("risiko_utama", dropna=False).size().reset_index(name="jumlah")
        fig_pie = px.pie(
            risk,
            names="risiko_utama",
            values="jumlah",
            hole=0.58,
            color_discrete_sequence=[RED, "#FF5252", "#FF8A80", DARK_RED_SHAPE, "#D32F2F", "#FFCDD2"],
            title=tr("Komposisi Risiko Utama", "Main Hazard Composition", "主要災害リスクの構成")
        )
        st.plotly_chart(make_plot(fig_pie, 460), use_container_width=True)

# ---------- TAB 1: PETA SATELIT & ALA GOOGLE MAPS (go.Scattermap) ----------
with tabs[1]:
    st.subheader(tr("🛰️ Peta Geospasial Interaktif (Satelit & Google Maps Style)", "🛰️ Interactive Geospatial Map (Satellite & Google Maps Style)", "🛰️ インタラクティブ地理空間マップ（衛星・Googleマップ風）"))

    col_map1, col_map2, col_map3 = st.columns([1.4, 1, 1])
    with col_map1:
        map_mode = st.radio(
            tr("Mode Tampilan Peta", "Map View Mode", "地図表示モード"),
            [
                tr("🗺️ Tampilan Google Maps (Jalan & Label)", "🗺️ Google Maps Style (Streets & Labels)", "🗺️ Googleマップ風（道路・地名）"),
                tr("🛰️ Tampilan Satelit (Citra Bumi)", "🛰️ Satellite View (Earth Imagery)", "🛰️ 衛星写真モード（航空画像）"),
                tr("🌐 Peta Standar (OpenStreetMap)", "🌐 Standard Map (OpenStreetMap)", "🌐 標準マップ (OpenStreetMap)")
            ],
            horizontal=False
        )
    with col_map2:
        zoom_level = st.slider(tr("Tingkat Zoom Peta", "Map Zoom Level", "地図ズームレベル"), 3, 10, 4)
    with col_map3:
        show_labels = st.checkbox(tr("Tampilkan Nama Provinsi di Peta", "Show Province Labels on Map", "地図上に州名を表示"), value=True)

    mapdf = view.copy()
    mapdf["lat"] = mapdf["provinsi"].map(lambda x: coords.get(str(x), (None, None))[0])
    mapdf["lon"] = mapdf["provinsi"].map(lambda x: coords.get(str(x), (None, None))[1])
    mapdf = mapdf.dropna(subset=["lat", "lon"])

    if len(mapdf):
        mapdf["kategori_risiko"] = mapdf["risiko_tinggi"].apply(
            lambda x: tr("Prioritas Tinggi (Merah)", "High Priority (Red)", "高優先度 (赤)") if x >= 1
            else tr("Pemantauan Standar (Merah Muda)", "Standard Monitoring (Coral)", "標準監視 (ピンク)")
        )

        center_lat = mapdf["lat"].mean() if len(mapdf) == 1 else -2.5
        center_lon = mapdf["lon"].mean() if len(mapdf) == 1 else 118.0
        effective_zoom = 7 if len(mapdf) == 1 else zoom_level

        fig_map = go.Figure()
        is_sat = ("Satelit" in map_mode or "Satellite" in map_mode or "衛星" in map_mode)

        for kat, color_hex, sz_mult in [
            (tr("Prioritas Tinggi (Merah)", "High Priority (Red)", "高優先度 (赤)"), RED, 1.15),
            (tr("Pemantauan Standar (Merah Muda)", "Standard Monitoring (Coral)", "標準監視 (ピンク)"), "#FF6B6B", 0.95)
        ]:
            sub = mapdf[mapdf["kategori_risiko"] == kat]
            if len(sub):
                fig_map.add_trace(go.Scattermap(
                    lat=sub["lat"],
                    lon=sub["lon"],
                    mode="markers+text" if show_labels else "markers",
                    name=kat,
                    text=sub["provinsi"],
                    textposition="top center",
                    textfont=dict(
                        size=11,
                        color="#FFFFFF" if (is_sat or dark) else "#111111"
                    ),
                    marker=dict(
                        size=(sub["sekolah_terdata"] / max(1, sub["sekolah_terdata"].max()) * 24 + 10) * sz_mult,
                        color=color_hex,
                        opacity=0.92
                    ),
                    customdata=sub[["wilayah", "sekolah_terdata", "risiko_utama", "skor_kesiapsiagaan", "simulasi_pct"]].values,
                    hovertemplate=(
                        "<b>%{text}</b><br>"
                        f"{tr('Kawasan', 'Region', '地域')}: %{{customdata[0]}}<br>"
                        f"{tr('Sekolah Terdata', 'Schools', '学校数')}: %{{customdata[1]:,}}<br>"
                        f"{tr('Risiko Utama', 'Main Hazard', '主要リスク')}: %{{customdata[2]}}<br>"
                        f"{tr('Skor SPAB', 'SPAB Score', '防災スコア')}: %{{customdata[3]:.1f}}/100<br>"
                        f"{tr('Simulasi', 'Drills', '訓練実施率')}: %{{customdata[4]:.1f}}%<extra></extra>"
                    )
                ))

        if is_sat:
            map_cfg = dict(
                style="white-bg",
                layers=[
                    {
                        "below": "traces",
                        "sourcetype": "raster",
                        "sourceattribution": "Esri World Imagery (Satellite)",
                        "source": [
                            "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
                        ]
                    },
                    {
                        "below": "traces",
                        "sourcetype": "raster",
                        "source": [
                            "https://services.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}"
                        ]
                    }
                ],
                center=dict(lat=center_lat, lon=center_lon),
                zoom=effective_zoom
            )
        elif "Google Maps" in map_mode or "Googleマップ" in map_mode:
            map_cfg = dict(
                style="carto-positron" if not dark else "carto-darkmatter",
                center=dict(lat=center_lat, lon=center_lon),
                zoom=effective_zoom
            )
        else:
            map_cfg = dict(
                style="open-street-map",
                center=dict(lat=center_lat, lon=center_lon),
                zoom=effective_zoom
            )

        fig_map.update_layout(
            map=map_cfg,
            height=620,
            margin=dict(l=0, r=0, t=10, b=0),
            paper_bgcolor=CARD_ALT,
            legend=dict(
                yanchor="top", y=0.98, xanchor="left", x=0.01,
                bgcolor="rgba(255,255,255,0.92)" if not dark else "rgba(59,10,16,0.94)",
                font=dict(color="#111111" if not dark else "#FFFFFF")
            )
        )
        st.plotly_chart(fig_map, use_container_width=True)
    else:
        st.info(tr("Belum ada nama provinsi yang cocok dengan koordinat peta.", "No province names matched the map coordinates.", "地図座標に一致する州名がありません。"))

# ---------- TAB 2: ANALISIS ----------
with tabs[2]:
    st.subheader(tr("Analisis Komponen Kesiapsiagaan", "Preparedness Component Analytics", "防災構成要素の分析"))
    components = pd.DataFrame({
        tr("Komponen", "Component", "構成要素"): [
            tr("Jalur Evakuasi", "Evacuation Routes", "避難経路"),
            tr("Titik Kumpul", "Assembly Points", "避難場所"),
            tr("Rambu Bencana", "Safety Signs", "防災標識"),
            tr("Simulasi Rutin", "Regular Drills", "定期避難訓練")
        ],
        tr("Cakupan (%)", "Coverage (%)", "整備率 (%)"): [
            view[c].mean() if len(view) else 0
            for c in ["jalur_evakuasi_pct", "titik_kumpul_pct", "rambu_pct", "simulasi_pct"]
        ]
    })
    a, b = st.columns(2)
    with a:
        st.plotly_chart(make_plot(px.bar(
            components,
            x=tr("Komponen", "Component", "構成要素"),
            y=tr("Cakupan (%)", "Coverage (%)", "整備率 (%)"),
            color_discrete_sequence=[RED],
            range_y=[0, 100],
            text_auto=".1f",
            title=tr("Rata-rata Cakupan Komponen SPAB", "Average SPAB Component Coverage", "SPAB構成要素の平均整備率")
        )), use_container_width=True)
    with b:
        st.plotly_chart(make_plot(px.scatter(
            view,
            x="simulasi_pct",
            y="skor_kesiapsiagaan",
            size="sekolah_terdata",
            color="wilayah",
            hover_name="provinsi",
            color_discrete_sequence=[RED, "#FF5252", DARK_RED_SHAPE, "#FF8A80", "#E57373", "#D32F2F"],
            title=tr("Hubungan Simulasi Rutin vs Skor Kesiapsiagaan", "Regular Drills vs Preparedness Score", "避難訓練実施率と防災スコアの相関")
        )), use_container_width=True)
    st.dataframe(components, use_container_width=True, hide_index=True)

# ---------- TAB 3: DATA PROVINSI ----------
with tabs[3]:
    st.subheader(tr("Direktori Data Provinsi", "Provincial Data Directory", "州別データ一覧"))
    search_q = st.text_input(tr("🔍 Cari Provinsi atau Risiko Utama", "🔍 Search Province or Main Hazard", "🔍 州名または主要リスクを検索"))
    table_view = view.copy()
    if search_q.strip():
        mask = (
            table_view["provinsi"].astype(str).str.contains(search_q, case=False, na=False) |
            table_view["risiko_utama"].astype(str).str.contains(search_q, case=False, na=False)
        )
        table_view = table_view[mask]
    st.dataframe(table_view, use_container_width=True, hide_index=True)
    st.download_button(
        tr("⬇️ Unduh Data Terfilter (CSV)", "⬇️ Download Filtered Data (CSV)", "⬇️ フィルター済みデータをダウンロード (CSV)"),
        table_view.to_csv(index=False).encode("utf-8"),
        "spab_indonesia_filtered.csv",
        "text/csv"
    )

# ---------- TAB 4: 15 GAME SERU (5 GAME PER TINGKATAN: SD, SMP, SMA) ----------
with tabs[4]:
    st.subheader(tr(
        "🎮 Pusat 15 Game Aksi & Strategi SPAB (5 Game per Tingkatan)",
        "🎮 15 SPAB Action & Strategy Games (5 Games per Level)",
        "🎮 SPABアクション＆戦略ゲーム15選（各学年5種類）"
    ))
    st.write(tr(
        "Mainkan game bertema kejar bahaya/zombi, pembersihan jalur blok (block blast), kejar langkah, dan komando darurat yang terhubung langsung dengan materi kesiapsiagaan sekolah.",
        "Play hazard/zombie chase, block-clearing path games, step-dash challenges, and emergency command games linked directly to school safety materials.",
        "学校防災の学習内容と連動した、危険・ゾンビ追跡、ブロック消去経路、ダッシュ、緊急指揮ゲームに挑戦しましょう。"
    ))

    tingkatan = st.radio(
        tr("Pilih Tingkatan Sekolah", "Select School Level", "学年を選択"),
        [
            tr("🧒 SD (5 Game Seru)", "🧒 Elementary (5 Fun Games)", "🧒 小学生（5ゲーム）"),
            tr("🕵️ SMP (5 Game Seru)", "🕵️ Junior High (5 Fun Games)", "🕵️ 中学生（5ゲーム）"),
            tr("🧭 SMA (5 Game Seru)", "🧭 High School (5 Fun Games)", "🧭 高校生（5ゲーム）")
        ],
        horizontal=True
    )

    # ================= 5 GAME SD =================
    if tingkatan.startswith("🧒 SD") or tingkatan.startswith("🧒 Elementary") or tingkatan.startswith("🧒 小学生"):
        game_sd = st.selectbox(
            tr("Pilih Game SD (1 dari 5)", "Choose Elementary Game (1 of 5)", "小学生ゲームを選択（全5種）"),
            [
                tr("1. 🧟 Kejaran Tsunami & Reruntuhan (Escape Dash)", "1. 🧟 Tsunami & Debris Chase (Escape Dash)", "1. 🧟 津波・がれき追跡ダッシュ"),
                tr("2. 🧱 Block Blast Jalur Evakuasi Aman", "2. 🧱 Evacuation Path Block Blast", "2. 🧱 避難経路ブロックブラスト"),
                tr("3. 🎒 Sprint Tas Siaga Sebelum Sirine", "3. 🎒 Emergency Bag Sprint Before Siren", "3. 🎒 サイレン前の防災バッグ競争"),
                tr("4. 🪑 Refleks Lindungi Kepala (Drop-Cover-Hold)", "4. 🪑 Protect Head Reflex (Drop-Cover-Hold)", "4. 🪑 頭を守る反射アクション"),
                tr("5. 🟢 Labirin Rambu Hijau Menuju Titik Kumpul", "5. 🟢 Green Sign Maze to Assembly Point", "5. 🟢 避難場所への緑色標識迷路")
            ]
        )
        st.markdown('<div class="arena-box">', unsafe_allow_html=True)

        if game_sd.startswith("1."):
            if "sd1_pos" not in st.session_state: st.session_state.sd1_pos = 1
            if "sd1_zom" not in st.session_state: st.session_state.sd1_zom = 0
            st.markdown(f"#### {game_sd}")
            st.write(tr("Materi: Saat gempa/tsunami, bergerak cepat ke dataran tinggi/titik kumpul dan jangan berhenti mengambil mainan!", "Lesson: Move quickly to high ground/assembly point and never stop for toys!", "学習：地震・津波時はおもちゃに構わず高台・避難場所へ素早く移動しよう！"))
            c1, c2 = st.columns(2)
            c1.metric(tr("Posisi Kamu", "Your Position", "あなたの位置"), f"{st.session_state.sd1_pos}/10")
            c2.metric(tr("Jarak Gelombang/Bahaya", "Hazard Distance", "危険の接近度"), f"{st.session_state.sd1_zom}/10")
            b1, b2, b3 = st.columns(3)
            if b1.button(tr("🏃 Lari Ke Arah Aman (+2)", "🏃 Sprint to Safety (+2)", "🏃 安全地帯へダッシュ (+2)")):
                st.session_state.sd1_pos = min(10, st.session_state.sd1_pos + 2)
                st.session_state.sd1_zom = min(10, st.session_state.sd1_zom + random.choice([1, 2]))
            if b2.button(tr("🧸 Berhenti Ambil Mainan (-Bahaya)", "🧸 Stop for Toy (-Risky)", "🧸 おもちゃを拾う（危険）")):
                st.session_state.sd1_zom = min(10, st.session_state.sd1_zom + 3)
            if b3.button(tr("🔄 Ulangi Game", "🔄 Restart", "🔄 リセット")):
                st.session_state.sd1_pos, st.session_state.sd1_zom = 1, 0
            if st.session_state.sd1_pos >= 10 and st.session_state.sd1_zom < 10:
                st.success(tr("🏆 Selamat! Kamu sampai di titik kumpul aman sebelum bahaya menyusul!", "🏆 Safe! You reached the assembly point ahead of the hazard!", "🏆 避難成功！危険が迫る前に安全な避難場所へ到着しました！"))
            elif st.session_state.sd1_zom >= st.session_state.sd1_pos:
                st.error(tr("⚠️ Bahaya terlalu dekat! Jangan berhenti mengambil barang saat evakuasi.", "⚠️ Hazard caught up! Don't stop for items during evacuation.", "⚠️ 危険が迫りました！避難中は荷物に構わず進みましょう。"))

        elif game_sd.startswith("2."):
            if "sd2_grid" not in st.session_state:
                st.session_state.sd2_grid = [
                    ["🧱", "🧱", "🧱"],
                    ["🧱", "🟢", "🧱"],
                    ["🧒", "🧱", "🏁"]
                ]
            st.markdown(f"#### {game_sd}")
            st.write(tr("Materi: Singkirkan blok reruntuhan/penghalang (🧱) agar jalur evakuasi menuju titik kumpul (🏁) terbuka!", "Lesson: Blast away rubble blocks (🧱) to open the evacuation path to the assembly point (🏁)!", "学習：がれきブロック（🧱）を壊して避難場所（🏁）への経路を開通させよう！"))
            for r in range(3):
                cols = st.columns(3)
                for c in range(3):
                    cell = st.session_state.sd2_grid[r][c]
                    if cols[c].button(f"{cell} ({r+1},{c+1})", key=f"sd2_{r}_{c}", use_container_width=True):
                        if cell == "🧱":
                            st.session_state.sd2_grid[r][c] = "⬜"
                            st.rerun()
            left_blocks = sum(row.count("🧱") for row in st.session_state.sd2_grid)
            st.progress((9 - left_blocks) / 9)
            if left_blocks <= 3:
                st.success(tr("🎉 Jalur evakuasi bersih! Siswa bisa melintas dengan aman!", "🎉 Evacuation path cleared! Students can pass safely!", "🎉 避難経路がきれいになりました！安全に避難できます！"))
            if st.button(tr("🔄 Acak Blok Baru", "🔄 Reset Blocks", "🔄 ブロックを戻す")):
                st.session_state.sd2_grid = [["🧱", "🧱", "🧱"], ["🧱", "🟢", "🧱"], ["🧒", "🧱", "🏁"]]
                st.rerun()

        elif game_sd.startswith("3."):
            st.markdown(f"#### {game_sd}")
            st.write(tr("Materi: Pilih perlengkapan darurat yang benar untuk Tas Siaga Bencana.", "Lesson: Pick the right emergency gear for your Disaster Preparedness Bag.", "学習：防災バッグに入れる正しい非常用グッズを選びましょう。"))
            picks = st.multiselect(
                tr("Pilih maksimal 3 item:", "Pick up to 3 items:", "最大3つ選択："),
                [tr("Senter & Baterai", "Flashlight & Battery", "懐中電灯と電池"), tr("Air Minum", "Drinking Water", "飲料水"), tr("Peluit Darurat", "Emergency Whistle", "非常用ホイッスル"), tr("Pakaian Pesta", "Party Costume", "パーティー衣装")]
            )
            if st.button(tr("🚀 Berlari ke Titik Kumpul", "🚀 Dash to Assembly", "🚀 避難場所へダッシュ")):
                if tr("Pakaian Pesta", "Party Costume", "パーティー衣装") in picks:
                    st.error(tr("Pakaian pesta tidak dibutuhkan saat darurat!", "Party costume is not needed in an emergency!", "緊急時にパーティー衣装は不要です！"))
                elif len(picks) >= 2:
                    st.success(tr("🏅 Tas siap! Kamu berlari aman ke titik kumpul.", "🏅 Bag ready! You dashed safely to the assembly point.", "🏅 準備完了！安全に避難場所へダッシュできました。"))
                else:
                    st.warning(tr("Pilih minimal 2 perlengkapan penting!", "Select at least 2 essential items!", "重要なアイテムを2つ以上選んでください！"))

        elif game_sd.startswith("4."):
            st.markdown(f"#### {game_sd}")
            st.write(tr("Materi: Saat gempa mengguncang, lindungi kepala & leher dan berlindung di bawah meja kuat.", "Lesson: When an earthquake shakes, protect head & neck and take cover under a sturdy desk.", "学習：地震が揺れたら頭と首を守り、丈夫な机の下に隠れましょう。"))
            choice = st.radio(tr("Guncangan gempa dimulai! Tindakanmu:", "Earthquake shaking starts! Your move:", "地震の揺れが始まりました！どうする？"), [
                tr("Merunduk, lindungi kepala, dan pegangan kaki meja (Drop-Cover-Hold)", "Drop, cover head/neck, and hold on under a sturdy desk", "机の下に隠れて頭と首を守り、脚をしっかり持つ"),
                tr("Berdiri di bawah lampu gantung kelas", "Stand under hanging classroom lights", "教室の吊り照明の下に立つ")
            ])
            if st.button(tr("⚡ Uji Refleks Gempa", "⚡ Test Quake Reflex", "⚡ 地震反射テスト")):
                if choice.startswith("Merunduk") or choice.startswith("Drop") or choice.startswith("机の下"):
                    st.success(tr("🛡️ Refleks tepat! Aman dari benda jatuh!", "🛡️ Great reflex! Safe from falling objects!", "🛡️ ナイス反射！落下物から身を守れました！"))
                else:
                    st.error(tr("⚠️ Berbahaya! Lampu/benda gantung bisa jatuh saat gempa.", "⚠️ Dangerous! Hanging objects can fall during a quake.", "⚠️ 危険です！地震中は照明などの落下物に注意しましょう。"))

        else:
            if "sd5_step" not in st.session_state: st.session_state.sd5_step = 0
            st.markdown(f"#### {game_sd}")
            st.write(tr("Materi: Ikuti rambu evakuasi berwarna hijau menuju titik kumpul lapangan.", "Lesson: Follow green evacuation signs to the field assembly point.", "学習：校庭の避難場所へ続く緑色の避難標識に従いましょう。"))
            steps = [
                tr("Kelas Aman", "Safe Classroom", "安全な教室"),
                tr("Rambu Hijau Koridor", "Green Corridor Sign", "廊下の緑色標識"),
                tr("Tangga Darurat (Bukan Lift)", "Emergency Stairs (No Elevator)", "非常階段（エレベーター禁止）"),
                tr("Lapangan Titik Kumpul", "Field Assembly Point", "校庭の避難場所")
            ]
            st.progress((st.session_state.sd5_step + 1) / len(steps))
            st.info(f"📍 {steps[st.session_state.sd5_step]}")
            c1, c2 = st.columns(2)
            if c1.button(tr("➡️ Langkah Berikutnya", "➡️ Next Step", "➡️ 次のステップ")):
                st.session_state.sd5_step = min(len(steps) - 1, st.session_state.sd5_step + 1)
                st.rerun()
            if c2.button(tr("🔄 Mulai Lagi", "🔄 Start Over", "🔄 やり直す")):
                st.session_state.sd5_step = 0
                st.rerun()
            if st.session_state.sd5_step == len(steps) - 1:
                st.success(tr("🏅 Tiba di titik kumpul dengan selamat!", "🏅 Arrived safely at the assembly point!", "🏅 安全に避難場所へ到着しました！"))

        st.markdown('</div>', unsafe_allow_html=True)

    # ================= 5 GAME SMP =================
    elif tingkatan.startswith("🕵️ SMP") or tingkatan.startswith("🕵️ Junior") or tingkatan.startswith("🕵️ 中学生"):
        game_smp = st.selectbox(
            tr("Pilih Game SMP (1 dari 5)", "Choose Junior High Game (1 of 5)", "中学生ゲームを選択（全5種）"),
            [
                tr("1. 🧟 Kabur dari Asap & Api Koridor (Hazard Chase)", "1. 🧟 Escape Corridor Smoke & Fire (Hazard Chase)", "1. 🧟 廊下の煙・火災から脱出"),
                tr("2. 🧱 Block Blast Bersihkan Reruntuhan Jalur", "2. 🧱 Block Blast Clear Debris Path", "2. 🧱 がれき経路ブロックブラスト"),
                tr("3. 🧯 Aksi Cepat Pemadaman APAR", "3. 🧯 Fast Fire Extinguisher Action", "3. 🧯 消火器クイックアクション"),
                tr("4. 🔍 Pemburu Bahaya Lab & Perpustakaan", "4. 🔍 Lab & Library Hazard Hunter", "4. 🔍 理科室・図書室の危険ハンター"),
                tr("5. 🩹 Pos P3K Darurat Siswa", "5. 🩹 Student First Aid Triage", "5. 🩹 応急処置（ファーストエイド）挑戦")
            ]
        )
        st.markdown('<div class="arena-box">', unsafe_allow_html=True)

        if game_smp.startswith("1."):
            if "smp1_dist" not in st.session_state: st.session_state.smp1_dist = 100
            st.markdown(f"#### {game_smp}")
            st.write(tr("Materi: Menjauhlah dari asap tebal (merunduk agar tidak menghirup asap) dan keluar ke area terbuka.", "Lesson: Stay low beneath thick smoke and exit to an open area.", "学習：煙を吸い込まないよう低い姿勢で煙から離れ、屋外へ避難しましょう。"))
            st.metric(tr("Jarak ke Pintu Keluar Aman", "Distance to Safe Exit", "安全な出口までの距離"), f"{st.session_state.smp1_dist} m")
            col1, col2, col3 = st.columns(3)
            if col1.button(tr("🙇 Merunduk & Maju (-35m)", "🙇 Crouch & Advance (-35m)", "🙇 姿勢を低くして進む (-35m)")):
                st.session_state.smp1_dist = max(0, st.session_state.smp1_dist - 35)
            if col2.button(tr("🧍 Berdiri Tegak di Asap (+20m Bahaya)", "🧍 Stand Tall in Smoke (+20m Risk)", "🧍 煙の中で立ち上がる（危険+20m）")):
                st.session_state.smp1_dist = min(120, st.session_state.smp1_dist + 20)
            if col3.button(tr("🔄 Reset", "🔄 Reset", "🔄 リセット")):
                st.session_state.smp1_dist = 100
            if st.session_state.smp1_dist == 0:
                st.success(tr("🏆 Berhasil keluar dari area berasap dengan aman!", "🏆 Escaped the smoky area safely!", "🏆 煙のエリアから安全に脱出しました！"))

        elif game_smp.startswith("2."):
            if "smp2_blocks" not in st.session_state:
                st.session_state.smp2_blocks = [True, True, True, True, True, True]
            st.markdown(f"#### {game_smp}")
            st.write(tr("Materi: Hancurkan blok penghalang pintu darurat agar evakuasi siswa tidak macet.", "Lesson: Blast emergency exit blocks so student evacuation flows smoothly.", "学習：非常口の障害ブロックを壊して避難をスムーズにしましょう。"))
            cols = st.columns(6)
            for idx in range(6):
                lbl = "🧱" if st.session_state.smp2_blocks[idx] else "✅"
                if cols[idx].button(lbl, key=f"smp2_{idx}", use_container_width=True):
                    st.session_state.smp2_blocks[idx] = False
                    st.rerun()
            cleared = st.session_state.smp2_blocks.count(False)
            st.progress(cleared / 6)
            if cleared == 6:
                st.success(tr("🎯 Semua 6 blok penghalang hancur! Jalur evakuasi terbuka penuh!", "🎯 All 6 obstacle blocks blasted! Evacuation route wide open!", "🎯 6つの障害ブロックをすべて破壊！避難経路が開通しました！"))
            if st.button(tr("🔄 Muat Ulang Blok", "🔄 Reload Blocks", "🔄 ブロックをリセット")):
                st.session_state.smp2_blocks = [True] * 6
                st.rerun()

        elif game_smp.startswith("3."):
            st.markdown(f"#### {game_smp}")
            st.write(tr("Materi: Gunakan APAR sesuai prosedur PASS (Pull, Aim, Squeeze, Sweep) dan arahkan ke pangkal api.", "Lesson: Use a fire extinguisher via PASS (Pull, Aim, Squeeze, Sweep) aimed at the base of the fire.", "学習：消火器は火元に向けてPASS（ピンを抜く・狙う・握る・掃く）で使いましょう。"))
            step = st.radio(tr("Arahkan semprotan APAR ke mana?", "Aim the extinguisher nozzle at:", "消火器のノズルをどこに向ける？"), [
                tr("Pangkal api (bukan ujung lidah api)", "Base of the fire (not the top of the flames)", "炎の先端ではなく「火元」"),
                tr("Asap di langit-langit", "Smoke on the ceiling", "天井の煙")
            ])
            if st.button(tr("🧯 Semprotkan APAR", "🧯 Spray Extinguisher", "🧯 消火器を噴射")):
                if step.startswith("Pangkal") or step.startswith("Base") or "火元" in step:
                    st.success(tr("🔥 Api berhasil dikendalikan dengan aman!", "🔥 Fire controlled safely!", "🔥 火元を安全に鎮火しました！"))
                else:
                    st.error(tr("Arahkan ke pangkal api agar pemadaman efektif!", "Aim at the base of the fire for effective suppression!", "効果的に消火するには火元を狙いましょう！"))

        elif game_smp.startswith("4."):
            st.markdown(f"#### {game_smp}")
            st.write(tr("Materi: Identifikasi potensi bahaya di sekolah sebelum bencana terjadi.", "Lesson: Identify school hazards before disasters occur.", "学習：災害が起きる前に校内の危険箇所を特定しましょう。"))
            opts = st.multiselect(
                tr("Pilih titik bahaya:", "Select hazards:", "危険箇所を選択："),
                [tr("Rak tinggi tanpa pengait dinding", "Unanchored tall shelves", "壁に固定されていない高い棚"), tr("Kabel terbuka dekat air", "Exposed wires near water", "水辺のむき出し配線"), tr("Papan tulis bersih", "Clean whiteboard", "きれいなホワイトボード")]
            )
            if st.button(tr("✅ Cek Audit Bahaya", "✅ Check Hazard Audit", "✅ 危険監査を確認")):
                if tr("Papan tulis bersih", "Clean whiteboard", "きれいなホワイトボード") not in opts and len(opts) == 2:
                    st.success(tr("🕵️ Audit tepat! Semua bahaya utama ditemukan.", "🕵️ Spot-on audit! All main hazards found.", "🕵️ 的確な監査です！主要な危険箇所をすべて発見しました。"))
                else:
                    st.warning(tr("Pilih tepat 2 bahaya (rak tidak terikat & kabel dekat air) tanpa papan tulis.", "Pick exactly 2 hazards (unanchored shelf & wire near water) without the whiteboard.", "ホワイトボードを除き、2つの危険箇所を選んでください。"))

        else:
            st.markdown(f"#### {game_smp}")
            st.write(tr("Materi: Langkah pertolongan pertama dasar sambil menunggu petugas/guru terlatih.", "Lesson: Basic first aid steps while waiting for trained responders/teachers.", "学習：教員や救急隊員が到着するまでの基本応急処置を選びましょう。"))
            aid = st.selectbox(tr("Kondisi: Teman terkilir ringan saat evakuasi", "Scenario: Classmate has a mild sprain during drill", "状況：避難訓練中に友人が軽く足を捻挫しました"), [
                tr("Istirahatkan bagian cedera, kompres dingin, dan lapor tim P3K/guru", "Rest the injury, apply cold compress, and report to first-aid team/teacher", "患部を安静にして冷やし、救護班・教員に報告する"),
                tr("Memaksa berlari agar cepat sampai", "Force them to run to finish faster", "早く着くように無理やり走らせる")
            ])
            if st.button(tr("🩺 Terapkan P3K", "🩺 Apply First Aid", "🩺 応急処置を実行")):
                if aid.startswith("Istirahatkan") or aid.startswith("Rest") or "患部" in aid:
                    st.success(tr("🩹 Penanganan awal tepat dan aman!", "🩹 Proper and safe initial care!", "🩹 適切で安全な初期対応です！"))
                else:
                    st.error(tr("Jangan memaksa korban cedera untuk berlari!", "Never force an injured person to run!", "負傷者に無理やり走らせないでください！"))

        st.markdown('</div>', unsafe_allow_html=True)

    # ================= 5 GAME SMA =================
    else:
        game_sma = st.selectbox(
            tr("Pilih Game SMA (1 dari 5)", "Choose High School Game (1 of 5)", "高校生ゲームを選択（全5種）"),
            [
                tr("1. 🧟 Krisis Banjir & Reruntuhan (Command Escape)", "1. 🧟 Flood & Collapse Crisis (Command Escape)", "1. 🧟 洪水・倒壊危機からの指揮脱出"),
                tr("2. 🧱 Block Blast Rute Logistik & Evakuasi", "2. 🧱 Logistics & Evacuation Block Blast", "2. 🧱 物流・避難ルート ブロックブラスト"),
                tr("3. 📡 Tangkal Hoaks & Krisis Komunikasi", "3. 📡 Counter Hoaxes & Comms Crisis", "3. 📡 デマ対策・危機広報チャレンジ"),
                tr("4. 🏗️ Audit Mitigasi Struktural Sekolah", "4. 🏗️ School Structural Mitigation Audit", "4. 🏗️ 学校の構造防災監査ミッション"),
                tr("5. 🎖️ Komandan Posko Darurat Terpadu", "5. 🎖️ Unified Emergency Command Center", "5. 🎖️ 統合緊急対策本部コマンダー")
            ]
        )
        st.markdown('<div class="arena-box">', unsafe_allow_html=True)

        if game_sma.startswith("1."):
            if "sma1_safe" not in st.session_state: st.session_state.sma1_safe = 50
            st.markdown(f"#### {game_sma}")
            st.write(tr("Materi: Pimpin evakuasi kelompok siswa menuju titik aman sambil memprioritaskan kelompok rentan.", "Lesson: Lead student group evacuation to safety while prioritizing vulnerable peers.", "学習：要配慮者を優先しながら生徒グループを安全な場所へ避難誘導しましょう。"))
            st.metric(tr("Indeks Keselamatan Tim", "Team Safety Index", "チーム安全指数"), f"{st.session_state.sma1_safe}%")
            c1, c2, c3 = st.columns(3)
            if c1.button(tr("🤝 Evakuasi Terkoordinasi (+25%)", "🤝 Coordinated Evacuation (+25%)", "🤝 連携避難誘導 (+25%)")):
                st.session_state.sma1_safe = min(100, st.session_state.sma1_safe + 25)
            if c2.button(tr("⚡ Tinggalkan Rombongan (-30%)", "⚡ Split & Leave Group (-30%)", "⚡ 集団から離脱 (-30%)")):
                st.session_state.sma1_safe = max(0, st.session_state.sma1_safe - 30)
            if c3.button(tr("🔄 Ulangi", "🔄 Reset", "🔄 リセット")):
                st.session_state.sma1_safe = 50
            if st.session_state.sma1_safe >= 100:
                st.success(tr("🎖️ Misi komando sukses! Seluruh tim aman!", "🎖️ Command mission complete! Entire team safe!", "🎖️ 指揮ミッション成功！全員が無事です！"))

        elif game_sma.startswith("2."):
            if "sma2_grid" not in st.session_state:
                st.session_state.sma2_grid = [True] * 9
            st.markdown(f"#### {game_sma}")
            st.write(tr("Materi: Bersihkan blok hambatan akses logistik medis & evakuasi pada grid sekolah.", "Lesson: Blast access blocks for medical logistics and evacuation across the school grid.", "学習：医療物資と避難アクセスの障害ブロックを消去しましょう。"))
            for r in range(3):
                cols = st.columns(3)
                for c in range(3):
                    i = r * 3 + c
                    icon = "🧱" if st.session_state.sma2_grid[i] else "🚑"
                    if cols[c].button(icon, key=f"sma2_{i}", use_container_width=True):
                        st.session_state.sma2_grid[i] = False
                        st.rerun()
            done = st.session_state.sma2_grid.count(False)
            st.progress(done / 9)
            if done == 9:
                st.success(tr("🚑 Akses logistik & evakuasi terbuka 100%!", "🚑 Logistics & evacuation access 100% open!", "🚑 物資・避難ルートが100%開通しました！"))
            if st.button(tr("🔄 Reset Grid", "🔄 Reset Grid", "🔄 グリッドを戻す")):
                st.session_state.sma2_grid = [True] * 9
                st.rerun()

        elif game_sma.startswith("3."):
            st.markdown(f"#### {game_sma}")
            st.write(tr("Materi: Verifikasi informasi darurat sebelum dibagikan ke warga sekolah.", "Lesson: Verify emergency information before sharing with the school community.", "学習：学校コミュニティに共有する前に緊急情報を検証しましょう。"))
            msg = st.radio(tr("Pesan masuk tidak terverifikasi:", "Incoming unverified message:", "未確認の緊急メッセージ："), [
                tr("Tahan penyebaran, verifikasi ke BPBD/pihak sekolah resmi, lalu beri pengumuman resmi", "Hold sharing, verify with official authorities/school command, then issue official notice", "拡散を控え、防災機関・学校本部に確認してから公式案内を出す"),
                tr("Teruskan langsung ke semua grup kelas", "Forward immediately to all class chats", "すべてのクラスチャットにすぐ転送する")
            ])
            if st.button(tr("📡 Kirim Keputusan Humas", "📡 Submit Comms Decision", "📡 広報判断を送信")):
                if msg.startswith("Tahan") or msg.startswith("Hold") or "拡散を控え" in msg:
                    st.success(tr("📢 Komunikasi krisis tepat! Warga sekolah terhindar dari hoaks.", "📢 Sharp crisis comms! School community protected from hoaxes.", "📢 的確な危機広報です！デマから学校を守りました。"))
                else:
                    st.error(tr("⚠️ Menyebar info belum terverifikasi memicu kepanikan!", "⚠️ Spreading unverified news triggers panic!", "⚠️ 未確認情報の拡散はパニックを招きます！"))

        elif game_sma.startswith("4."):
            st.markdown(f"#### {game_sma}")
            st.write(tr("Materi: Prioritaskan mitigasi struktural & jalur akses aman sesuai anggaran.", "Lesson: Prioritize structural mitigation & safe access routes within budget.", "学習：予算内で構造的対策と安全な避難経路を優先しましょう。"))
            pts = st.slider(tr("Anggaran Mitigasi (Poin)", "Mitigation Budget (Points)", "対策予算（ポイント）"), 20, 100, 60, 10)
            picks = st.multiselect(tr("Pilih Fokus:", "Select Focus:", "重点項目を選択："), [
                tr("Perkuatan jalur evakuasi & rambu (35 poin)", "Reinforce evacuation paths & signs (35 pts)", "避難経路・標識の強化 (35点)"),
                tr("Audit keamanan bangunan (35 poin)", "Building safety audit (35 pts)", "建物安全監査 (35点)"),
                tr("Dekorasi aula serbaguna (30 poin)", "Auditorium decoration (30 pts)", "多目的ホールの装飾 (30点)")
            ])
            cost = (35 if len(picks) > 0 and tr("Perkuatan jalur evakuasi & rambu (35 poin)", "Reinforce evacuation paths & signs (35 pts)", "避難経路・標識の強化 (35点)") in picks else 0) + \
                   (35 if tr("Audit keamanan bangunan (35 poin)", "Building safety audit (35 pts)", "建物安全監査 (35点)") in picks else 0) + \
                   (30 if tr("Dekorasi aula serbaguna (30 poin)", "Auditorium decoration (30 pts)", "多目的ホールの装飾 (30点)") in picks else 0)
            if cost <= pts:
                st.success(tr(f"🏗️ Rencana valid! Terpakai {cost}/{pts} poin.", f"🏗️ Valid plan! Used {cost}/{pts} pts.", f"🏗️ 有効な計画です！{cost}/{pts}ポイント使用。"))
            else:
                st.error(tr(f"Melebihi anggaran ({cost}/{pts} poin)!", f"Over budget ({cost}/{pts} pts)!", f"予算超過（{cost}/{pts}ポイント）！"))

        else:
            st.markdown(f"#### {game_sma}")
            st.write(tr("Materi: Koordinasi lintas unit saat simulasi darurat sekolah.", "Lesson: Cross-unit coordination during a school emergency drill.", "学習：学校防災訓練中の各班連携を指揮しましょう。"))
            unit = st.selectbox(tr("Unit Utama yang Diaktifkan:", "Primary Unit Activated:", "優先稼働させる班："), [
                tr("Tim Evakuasi + Tim P3K + Pos Informasi Resmi", "Evacuation Team + First Aid + Official Info Desk", "避難班＋救護班＋公式情報窓口"),
                tr("Menghentikan seluruh koordinasi", "Halting all coordination", "すべての連携を停止")
            ])
            if st.button(tr("🎖️ Jalankan Komando", "🎖️ Execute Command", "🎖️ 指揮を実行")):
                if unit.startswith("Tim Evakuasi") or unit.startswith("Evacuation") or "避難班" in unit:
                    st.success(tr("🎖️ Komando terpadu berjalan efektif!", "🎖️ Unified command executed effectively!", "🎖️ 統合指揮が効果的に機能しました！"))
                else:
                    st.error(tr("Koordinasi wajib dipertahankan saat darurat!", "Coordination must be maintained in emergencies!", "緊急時は連携を維持する必要があります！"))

        st.markdown('</div>', unsafe_allow_html=True)

# ---------- TAB 5: ANALITIK LANJUTAN ----------
with tabs[5]:
    st.subheader(tr("🧠 Analitik Lanjutan & Simulator What-If", "🧠 Advanced Analytics & What-If Simulator", "🧠 高度分析・What-Ifシミュレーター"))
    col_w1, col_w2, col_w3 = st.columns(3)
    with col_w1:
        boost_evac = st.slider(tr("Tambah Jalur Evakuasi (%)", "Boost Evacuation Routes (%)", "避難経路整備率の増加 (%)"), 0, 30, 10)
    with col_w2:
        boost_drill = st.slider(tr("Tambah Simulasi Rutin (%)", "Boost Drill Coverage (%)", "避難訓練実施率の増加 (%)"), 0, 30, 15)
    with col_w3:
        boost_sign = st.slider(tr("Tambah Rambu & Titik Kumpul (%)", "Boost Signs & Assembly (%)", "標識・避難場所の増加 (%)"), 0, 30, 10)

    curr_avg = view["skor_kesiapsiagaan"].mean() if len(view) else 0
    proj_avg = min(100.0, curr_avg + (boost_evac * 0.35 + boost_drill * 0.40 + boost_sign * 0.25))

    m1, m2, m3 = st.columns(3)
    m1.metric(tr("Skor Saat Ini", "Current Score", "現在のスコア"), f"{curr_avg:.1f}")
    m2.metric(tr("Proyeksi Skor Baru", "Projected Score", "予測スコア"), f"{proj_avg:.1f}", f"+{proj_avg - curr_avg:.1f}")
    m3.metric(tr("Target Nasional", "National Target", "国家目標値"), "85.0", f"{proj_avg - 85.0:.1f}")

# ---------- TAB 6: WORKSPACE & ADMIN ----------
with tabs[6]:
    st.subheader(tr("🧰 Workspace, Simpan Tampilan & Kamus Data", "🧰 Workspace, Saved Views & Data Dictionary", "🧰 ワークスペース・表示保存・データ辞書"))
    col_ws1, col_ws2 = st.columns(2)
    with col_ws1:
        view_name = st.text_input(tr("Nama Tampilan", "View Name", "表示名"), placeholder="Fokus Sumatera")
        if st.button(tr("Simpan Tampilan Aktif", "Save Active View", "現在の設定を保存")):
            if view_name.strip():
                st.session_state.saved_views[view_name] = {
                    "provinsi": province,
                    "kawasan": region,
                    "min_skor": min_score
                }
                st.success(tr(f"Tampilan '{view_name}' tersimpan!", f"View '{view_name}' saved!", f"表示「{view_name}」を保存しました！"))
        if st.session_state.saved_views:
            st.json(st.session_state.saved_views)

    with col_ws2:
        dict_df = pd.DataFrame([
            ("sekolah_terdata", tr("Jumlah sekolah terdata SPAB", "Schools recorded in SPAB", "SPAB登録学校数")),
            ("risiko_tinggi", tr("1 = Risiko tinggi, 0 = Standar", "1 = High risk, 0 = Standard", "1 = 高リスク、0 = 標準")),
            ("skor_kesiapsiagaan", tr("Indeks kesiapsiagaan (0–100)", "Preparedness index (0–100)", "防災準備指数 (0–100)"))
        ], columns=[tr("Kolom", "Column", "列名"), tr("Definisi", "Definition", "定義")])
        st.dataframe(dict_df, use_container_width=True, hide_index=True)

# ---------- TAB 7: PANDUAN ----------
with tabs[7]:
    st.subheader(tr("📘 Panduan Dashboard SPAB", "📘 SPAB Dashboard Guide", "📘 SPABダッシュボードガイド"))
    st.write(tr(
        "Gunakan sidebar untuk mengganti bahasa (Indonesia, English, 日本語), mode gelap/terang, serta filter wilayah.",
        "Use the sidebar to switch languages (Indonesian, English, Japanese), dark/light mode, and region filters.",
        "サイドバーから言語（インドネシア語・英語・日本語）、ダーク/ライトモード、地域フィルターを切り替えられます。"
    ))

st.markdown("---")
st.caption(tr(
    "Dashboard SPAB Indonesia • Edukasi dan Monitoring Kesiapsiagaan Bencana Sekolah.",
    "SPAB Indonesia Dashboard • School Disaster Preparedness Education and Monitoring.",
    "SPABインドネシア ダッシュボード • 学校防災教育・監視プラットフォーム"
))
