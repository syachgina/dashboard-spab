import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from datetime import datetime
import random

st.set_page_config(
    page_title="SPAB Indonesia",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- 1. BAHASA (INDONESIA, ENGLISH, 日本語) ----------
with st.sidebar:
    st.markdown("### Bahasa / Language / 言語")
    lang = st.radio(
        "Pilih Bahasa",
        ["Indonesia", "English", "日本語"],
        horizontal=True,
        label_visibility="collapsed"
    )
    # Default Mode Gelap aktif (value=True)
    dark = st.toggle(
        "Mode Gelap / Dark / ダーク" if lang == "Indonesia" else (
            "Dark Mode" if lang == "English" else "ダークモード"
        ),
        value=True
    )
    st.divider()

def tr(id_text, en_text, ja_text):
    if lang == "Indonesia":
        return id_text
    elif lang == "English":
        return en_text
    return ja_text

# ---------- 2. TEMA MERAH BERGRADASI & PUTIH ----------
if dark:
    BG = "#1A0406"
    SIDEBAR_GRAD = "linear-gradient(180deg, #52060D 0%, #360409 55%, #1F0205 100%)"
    SHAPE_GRAD = "linear-gradient(135deg, #E60012 0%, #9E000D 55%, #5E040C 100%)"
    CARD_GRAD = "linear-gradient(145deg, #4A070E 0%, #2B0408 100%)"
    TABLE_ROW_EVEN = "linear-gradient(90deg, #42060D 0%, #5C0A13 100%)"
    TABLE_ROW_ODD = "linear-gradient(90deg, #300409 0%, #48070E 100%)"
    UPLOAD_BG = "linear-gradient(135deg, #9E000D 0%, #61050D 100%)"
    DELTA_BG = "linear-gradient(135deg, #A80010 0%, #6B060E 100%)"
    TEXT = "#FFFFFF"
    BORDER = "#C9182B"
    RED = "#E60012"
    RED_DARK = "#7A0712"
    PLOT_BG = "#2B0408"
    GRID_COLOR = "rgba(255, 255, 255, 0.16)"
else:
    BG = "#FFFFFF"
    SIDEBAR_GRAD = "linear-gradient(180deg, #FFFFFF 0%, #FFE6E9 55%, #FFCCD2 100%)"
    SHAPE_GRAD = "linear-gradient(135deg, #E60012 0%, #B30010 55%, #7A0610 100%)"
    CARD_GRAD = "linear-gradient(145deg, #FFF7F8 0%, #FFE4E8 100%)"
    TABLE_ROW_EVEN = "linear-gradient(90deg, #FFE4E8 0%, #FFCCD2 100%)"
    TABLE_ROW_ODD = "linear-gradient(90deg, #FFF5F6 0%, #FFDCE0 100%)"
    UPLOAD_BG = "linear-gradient(135deg, #D90014 0%, #8F000D 100%)"
    DELTA_BG = "linear-gradient(135deg, #C90012 0%, #850510 100%)"
    TEXT = "#111111"
    BORDER = "#DC5A68"
    RED = "#D90012"
    RED_DARK = "#7A0610"
    PLOT_BG = "#FFF7F8"
    GRID_COLOR = "rgba(17, 17, 17, 0.14)"

SIDEBAR_TEXT = "#FFFFFF" if dark else "#111111"
SIDEBAR_CARD = "rgba(255, 255, 255, 0.14)" if dark else "#FFFFFF"

st.markdown(f"""
<style>
:root {{ color-scheme: {'dark' if dark else 'light'}; }}

.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"],
[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"] {{
  background: {BG} !important;
  color: {TEXT} !important;
  font-family: 'Inter', 'Segoe UI', 'Hiragino Sans', sans-serif;
}}

/* Tulisan utama: hitam pada layar terang, putih pada layar gelap */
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

/* Sidebar */
[data-testid="stSidebar"], [data-testid="stSidebar"] > div, [data-testid="stSidebarContent"] {{
  background: {SIDEBAR_GRAD} !important;
  border-right: 2px solid {BORDER} !important;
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
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{
  color: {SIDEBAR_TEXT} !important;
}}

/* File uploader di sidebar */
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {{
  background: {SIDEBAR_CARD} !important;
  border: 2px dashed {RED} !important;
  border-radius: 12px !important;
}}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] *,
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] small,
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] span {{
  color: {SIDEBAR_TEXT} !important;
}}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button,
[data-testid="stBaseButton-secondary"] {{
  background: {UPLOAD_BG} !important;
  color: #FFFFFF !important;
  border: 1px solid #FFFFFF !important;
  border-radius: 8px !important;
  font-weight: 700 !important;
}}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button *,
[data-testid="stBaseButton-secondary"] * {{
  color: #FFFFFF !important;
}}
[data-testid="stSidebar"] svg {{
  fill: {SIDEBAR_TEXT} !important;
  color: {SIDEBAR_TEXT} !important;
}}

/* Selectbox & input */
div[data-baseweb="select"] > div, .stTextInput input, .stNumberInput input,
.stTextArea textarea, [data-baseweb="base-input"] {{
  background: {CARD_GRAD} !important;
  color: {TEXT} !important;
  border: 1.5px solid {BORDER} !important;
  border-radius: 10px !important;
}}
[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
  background: {SIDEBAR_CARD} !important;
  color: {SIDEBAR_TEXT} !important;
  border: 1.5px solid {BORDER} !important;
}}

/* Dropdown menu */
ul[data-baseweb="menu"], div[data-baseweb="popover"], div[data-baseweb="popover"] > div {{
  background: {CARD_GRAD} !important;
  border: 1.5px solid {BORDER} !important;
}}
ul[data-baseweb="menu"] li, ul[data-baseweb="menu"] div, ul[data-baseweb="menu"] span {{
  color: {TEXT} !important;
  background: transparent !important;
}}
ul[data-baseweb="menu"] li:hover {{
  background: {SHAPE_GRAD} !important;
  color: #FFFFFF !important;
}}

/* Metric cards & pil delta */
[data-testid="stMetric"] {{
  background: {CARD_GRAD} !important;
  border: 1.5px solid {BORDER} !important;
  border-top: 5px solid {RED} !important;
  padding: 18px !important;
  border-radius: 14px !important;
  box-shadow: 0 6px 18px rgba(158, 0, 13, 0.12);
}}
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * {{
  color: {TEXT} !important;
  font-weight: 700 !important;
}}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {{
  color: {TEXT} !important;
  font-weight: 900 !important;
}}
[data-testid="stMetricDelta"], [data-testid="stMetricDelta"] > div {{
  background: {DELTA_BG} !important;
  color: #FFFFFF !important;
  border: 1px solid #FFFFFF !important;
  border-radius: 999px !important;
  padding: 2px 10px !important;
  font-weight: 700 !important;
}}
[data-testid="stMetricDelta"] * {{
  color: #FFFFFF !important;
  fill: #FFFFFF !important;
}}

/* Tombol */
.stButton > button, .stDownloadButton > button {{
  background: {SHAPE_GRAD} !important;
  color: #FFFFFF !important;
  border: 1px solid #FFFFFF !important;
  border-radius: 10px !important;
  font-weight: 700 !important;
  box-shadow: 0 4px 12px rgba(158, 0, 13, 0.22);
}}
.stButton > button *, .stDownloadButton > button * {{
  color: #FFFFFF !important;
}}

/* Tabel HTML Merah Bergradasi */
.spab-table-wrap {{
  width: 100%;
  overflow-x: auto;
  border-radius: 14px;
  border: 2px solid {RED};
  box-shadow: 0 6px 18px rgba(158, 0, 13, 0.15);
  margin: 12px 0 18px 0;
  background: {CARD_GRAD};
}}
.spab-table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}}
.spab-table thead tr {{
  background: linear-gradient(135deg, #7A0610 0%, #C90012 55%, #FF4D5A 100%) !important;
}}
.spab-table th {{
  color: #FFFFFF !important;
  font-weight: 800 !important;
  text-align: left;
  padding: 12px 14px;
  border-bottom: 2px solid {RED_DARK};
  white-space: nowrap;
}}
.spab-table tbody tr:nth-child(even) {{
  background: {TABLE_ROW_EVEN} !important;
}}
.spab-table tbody tr:nth-child(odd) {{
  background: {TABLE_ROW_ODD} !important;
}}
.spab-table td {{
  color: {TEXT} !important;
  font-weight: 700;
  padding: 11px 14px;
  border-bottom: 1px solid {BORDER};
}}

/* Expander */
[data-testid="stExpander"] {{
  background: {CARD_GRAD} !important;
  border: 1.5px solid {BORDER} !important;
  border-radius: 12px !important;
}}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * {{
  color: {TEXT} !important;
}}

/* Hero banner */
.hero {{
  background: linear-gradient(120deg, #6E050E 0%, #C90012 52%, #FF3B4A 100%);
  color: #FFFFFF !important;
  padding: 28px 34px;
  border-radius: 18px;
  border: 2px solid #FFFFFF;
  box-shadow: 0 10px 26px rgba(158, 0, 13, 0.25);
  margin-bottom: 20px;
}}
.hero, .hero * {{
  color: #FFFFFF !important;
}}
.badge-white {{
  display: inline-block;
  background: linear-gradient(135deg, #8F000D, #D90014);
  color: #FFFFFF !important;
  border: 1px solid #FFFFFF;
  padding: 4px 12px;
  border-radius: 99px;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.8px;
}}

/* Arena game */
.arena-box {{
  background: {CARD_GRAD};
  border: 2px solid {BORDER};
  border-radius: 16px;
  padding: 18px;
  margin: 12px 0;
  box-shadow: 0 6px 16px rgba(158, 0, 13, 0.14);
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
  border-bottom: 3px solid {RED} !important;
  font-weight: 900 !important;
}}
div[data-testid="stTabs"] button[aria-selected="true"] * {{
  color: {RED if not dark else "#FF6B76"} !important;
}}
</style>
""", unsafe_allow_html=True)

def render_red_table(dataframe):
    html_table = dataframe.to_html(index=False, classes="spab-table", border=0)
    st.markdown(f'<div class="spab-table-wrap">{html_table}</div>', unsafe_allow_html=True)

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
st.sidebar.title(tr("Filter & Kontrol", "Filters & Controls", "フィルターと設定"))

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
st.sidebar.caption(f"{tr('Pembaruan Data', 'Last Sync', '最終更新')}: {datetime.now().strftime('%d %b %Y, %H:%M')}")

# ---------- 5. HERO HEADER ----------
st.markdown(f"""
<div class="hero">
  <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
    <span class="badge-white">INDONESIA • SAFE SCHOOL SYSTEM • 学校防災</span>
    <span style="font-size:12px; font-weight:800; color:#FFFFFF !important;">SPAB NASIONAL MONITORING</span>
  </div>
  <h1 style="margin:12px 0 6px; font-size:36px; font-weight:900; color:#FFFFFF !important;">SPAB INDONESIA</h1>
  <div style="font-size:18px; font-weight:700; color:#FFFFFF !important;">
    {tr("Satuan Pendidikan Aman Bencana", "Safe School Disaster Preparedness", "災害に強い学校づくり (SPAB)")}
  </div>
  <div style="margin-top:8px; font-size:14px; color:#FFFFFF !important;">
    {tr("Pemantauan risiko bencana, peta satelit & Google Maps style, analitik lanjutan, dan 15 game edukasi SPAB.",
        "Disaster risk monitoring, satellite & Google Maps style maps, advanced analytics, and 15 SPAB educational games.",
        "災害リスク監視、衛星・Googleマップ風地図、高度分析、15種類のSPAB防災ゲーム。")}
  </div>
</div>
""", unsafe_allow_html=True)

tabs = st.tabs([
    tr("Ringkasan", "Overview", "概要"),
    tr("Peta Satelit & Maps", "Satellite & Maps", "衛星・地図マップ"),
    tr("Analisis", "Analytics", "分析"),
    tr("Data Provinsi", "Province Data", "州別データ"),
    tr("15 Game SPAB", "15 SPAB Games", "15種類の防災ゲーム"),
    tr("Analitik Lanjutan", "Advanced Analytics", "高度分析・予測"),
    tr("Workspace & Admin", "Workspace & Admin", "管理・ワークスペース"),
    tr("Panduan", "Guide", "ガイド")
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

def make_plot(fig, height=440):
    fig.update_layout(
        height=height,
        margin=dict(l=16, r=16, t=68, b=16),
        paper_bgcolor=PLOT_BG,
        plot_bgcolor=PLOT_BG,
        font=dict(color=TEXT, size=12),
        title=dict(font=dict(color=TEXT, size=15), y=0.96, x=0.02),
        legend=dict(font=dict(color=TEXT, size=12), title=dict(font=dict(color=TEXT, size=12))),
        xaxis=dict(
            tickfont=dict(color=TEXT, size=11),
            title=dict(font=dict(color=TEXT, size=12)),
            gridcolor=GRID_COLOR,
            zerolinecolor=GRID_COLOR
        ),
        yaxis=dict(
            tickfont=dict(color=TEXT, size=11),
            title=dict(font=dict(color=TEXT, size=12)),
            gridcolor=GRID_COLOR,
            zerolinecolor=GRID_COLOR
        )
    )
    return fig

# ---------- TAB 0: RINGKASAN ----------
with tabs[0]:
    st.subheader(tr("Ringkasan Nasional Kesiapsiagaan SPAB", "National SPAB Preparedness Overview", "全国SPAB防災準備状況の概要"))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(tr("Provinsi Ditampilkan", "Provinces Shown", "表示州数"), f"{view.provinsi.nunique()}/38")
    c2.metric(tr("Sekolah Terdata", "Schools Recorded", "登録学校数"), f"{int(view.sekolah_terdata.sum()):,}")
    c3.metric(tr("Skor Kesiapsiagaan", "Preparedness Score", "防災準備スコア"), f"{view.skor_kesiapsiagaan.mean():.1f}/100" if len(view) else "0")
    c4.metric(tr("Cakupan Simulasi", "Drill Coverage", "避難訓練実施率"), f"{view.simulasi_pct.mean():.1f}%" if len(view) else "0%")

    st.caption(tr(
        "Angka mengikuti filter aktif. Data bawaan bersifat demonstrasi antarmuka.",
        "Figures reflect active filters. Built-in values are interface demonstration data.",
        "数値は現在のフィルターに基づきます。初期データはデモ用サンプルです。"
    ))

    left, right = st.columns([1.3, 1])
    with left:
        fig_bar = px.bar(
            view.sort_values("skor_kesiapsiagaan", ascending=True).tail(15),
            x="skor_kesiapsiagaan",
            y="provinsi",
            orientation="h",
            color="skor_kesiapsiagaan",
            color_continuous_scale=[[0, "#FFB3BA"], [0.5, "#E60012"], [1, "#6E050E"]],
            labels={
                "skor_kesiapsiagaan": tr("Skor Kesiapsiagaan", "Preparedness Score", "防災準備スコア"),
                "provinsi": tr("Provinsi", "Province", "州")
            },
            title=tr("Peringkat Skor Kesiapsiagaan (Top 15)", "Preparedness Score Ranking (Top 15)", "防災準備スコアランキング (上位15州)")
        )
        fig_bar.update_coloraxes(showscale=False)
        st.plotly_chart(make_plot(fig_bar, 470), use_container_width=True)

    with right:
        risk = view.groupby("risiko_utama", dropna=False).size().reset_index(name="jumlah")
        fig_pie = px.pie(
            risk,
            names="risiko_utama",
            values="jumlah",
            hole=0.58,
            color_discrete_sequence=["#E60012", "#B30010", "#7A0610", "#FF4D5A", "#FF8A93", "#FFB3BA"],
            title=tr("Komposisi Risiko Utama", "Main Hazard Composition", "主要災害リスクの構成")
        )
        fig_pie.update_traces(textfont=dict(color="#FFFFFF"))
        st.plotly_chart(make_plot(fig_pie, 470), use_container_width=True)

# ---------- TAB 1: PETA SATELIT & ALA GOOGLE MAPS ----------
with tabs[1]:
    st.subheader(tr("Peta Geospasial Interaktif (Satelit & Google Maps Style)", "Interactive Geospatial Map (Satellite & Google Maps Style)", "インタラクティブ地理空間マップ（衛星・Googleマップ風）"))

    col_map1, col_map2, col_map3 = st.columns([1.4, 1, 1])
    with col_map1:
        map_mode = st.radio(
            tr("Mode Tampilan Peta", "Map View Mode", "地図表示モード"),
            [
                tr("Tampilan Google Maps (Jalan & Label)", "Google Maps Style (Streets & Labels)", "Googleマップ風（道路・地名）"),
                tr("Tampilan Satelit (Citra Bumi)", "Satellite View (Earth Imagery)", "衛星写真モード（航空画像）"),
                tr("Peta Standar (OpenStreetMap)", "Standard Map (OpenStreetMap)", "標準マップ (OpenStreetMap)")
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
            lambda x: tr("Prioritas Tinggi", "High Priority", "高優先度") if x >= 1
            else tr("Pemantauan Standar", "Standard Monitoring", "標準監視")
        )

        center_lat = mapdf["lat"].mean() if len(mapdf) == 1 else -2.5
        center_lon = mapdf["lon"].mean() if len(mapdf) == 1 else 118.0
        effective_zoom = 7 if len(mapdf) == 1 else zoom
