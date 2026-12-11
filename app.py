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
    dark = st.toggle(
        "Mode Gelap / Dark / ダーク" if lang == "Indonesia" else (
            "Dark Mode" if lang == "English" else "ダークモード"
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
    # Sidebar putih agak kemerahan bergradasi
    SIDEBAR_GRAD = "linear-gradient(180deg, #FFFFFF 0%, #FFE6E9 55%, #FFCCD2 100%)"
    SHAPE_GRAD = "linear-gradient(135deg, #E60012 0%, #B30010 55%, #7A0610 100%)"
    CARD_GRAD = "linear-gradient(145deg, #FFF7F8 0%, #FFE4E8 100%)"
    TABLE_ROW_EVEN = "linear-gradient(90deg, #FFE4E8 0%, #FFCCD2 100%)"
    TABLE_ROW_ODD = "linear-gradient(90deg, #FFF5F6 0%, #FFDCE0 100%)"
    UPLOAD_BG = "linear-gradient(135deg, #D90014 0%, #8F000D 100%)"
    DELTA_BG = "linear-gradient(135deg, #C90012 0%, #850510 100%)"
    TEXT = "#111111"       # Tulisan gelap/hitam pada layar terang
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

/* Sidebar putih agak kemerahan */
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

/* Tabel HTML Merah Bergradasi dengan Tulisan Gelap (Terang) / Terang (Gelap) */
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
        effective_zoom = 7 if len(mapdf) == 1 else zoom_level

        fig_map = go.Figure()
        is_sat = ("Satelit" in map_mode or "Satellite" in map_mode or "衛星" in map_mode)

        for kat, color_hex, sz_mult in [
            (tr("Prioritas Tinggi", "High Priority", "高優先度"), "#C90012", 1.15),
            (tr("Pemantauan Standar", "Standard Monitoring", "標準監視"), "#FF5A67", 0.95)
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
            paper_bgcolor=PLOT_BG,
            legend=dict(
                yanchor="top", y=0.98, xanchor="left", x=0.01,
                bgcolor="rgba(255,245,246,0.95)" if not dark else "rgba(74,7,14,0.95)",
                font=dict(color="#111111" if not dark else "#FFFFFF")
            )
        )
        st.plotly_chart(fig_map, use_container_width=True)
    else:
        st.info(tr("Belum ada nama provinsi yang cocok dengan koordinat peta.", "No province names matched the map coordinates.", "地図座標に一致する州名がありません。"))

# ---------- TAB 2: ANALISIS ----------
with tabs[2]:
    st.subheader(tr("Analisis Komponen Kesiapsiagaan", "Preparedness Component Analytics", "防災構成要素の分析"))
    comp_col = tr("Komponen", "Component", "構成要素")
    cov_col = tr("Cakupan (%)", "Coverage (%)", "整備率 (%)")
    components = pd.DataFrame({
        comp_col: [
            tr("Jalur Evakuasi", "Evacuation Routes", "避難経路"),
            tr("Titik Kumpul", "Assembly Points", "避難場所"),
            tr("Rambu Bencana", "Safety Signs", "防災標識"),
            tr("Simulasi Rutin", "Regular Drills", "定期避難訓練")
        ],
        cov_col: [
            round(view[c].mean(), 1) if len(view) else 0.0
            for c in ["jalur_evakuasi_pct", "titik_kumpul_pct", "rambu_pct", "simulasi_pct"]
        ]
    })
    a, b = st.columns(2)
    with a:
        fig_comp = px.bar(
            components,
            x=comp_col,
            y=cov_col,
            color_discrete_sequence=["#C90012"],
            range_y=[0, 105],
            text_auto=".1f",
            title=tr("Rata-rata Cakupan Komponen SPAB", "Average SPAB Component Coverage", "SPAB構成要素の平均整備率")
        )
        fig_comp.update_traces(textfont=dict(color="#FFFFFF"))
        st.plotly_chart(make_plot(fig_comp, 440), use_container_width=True)
    with b:
        fig_scat = px.scatter(
            view,
            x="simulasi_pct",
            y="skor_kesiapsiagaan",
            size="sekolah_terdata",
            color="wilayah",
            hover_name="provinsi",
            labels={
                "simulasi_pct": tr("Cakupan Simulasi (%)", "Drill Coverage (%)", "避難訓練実施率 (%)"),
                "skor_kesiapsiagaan": tr("Skor Kesiapsiagaan", "Preparedness Score", "防災準備スコア"),
                "wilayah": tr("Kawasan", "Region", "地域")
            },
            color_discrete_sequence=["#E60012", "#A80010", "#6E050E", "#FF4D5A", "#FF8A93", "#D93848"],
            title=tr("Hubungan Simulasi Rutin vs Skor Kesiapsiagaan", "Regular Drills vs Preparedness Score", "避難訓練実施率と防災スコアの相関")
        )
        st.plotly_chart(make_plot(fig_scat, 440), use_container_width=True)

    render_red_table(components)

# ---------- TAB 3: DATA PROVINSI ----------
with tabs[3]:
    st.subheader(tr("Direktori Data Provinsi", "Provincial Data Directory", "州別データ一覧"))
    search_q = st.text_input(tr("Cari Provinsi atau Risiko Utama", "Search Province or Main Hazard", "州名または主要リスクを検索"))
    table_view = view.copy()
    if search_q.strip():
        mask = (
            table_view["provinsi"].astype(str).str.contains(search_q, case=False, na=False) |
            table_view["risiko_utama"].astype(str).str.contains(search_q, case=False, na=False)
        )
        table_view = table_view[mask]
    render_red_table(table_view)
    st.download_button(
        tr("Unduh Data Terfilter (CSV)", "Download Filtered Data (CSV)", "フィルター済みデータをダウンロード (CSV)"),
        table_view.to_csv(index=False).encode("utf-8"),
        "spab_indonesia_filtered.csv",
        "text/csv"
    )

# ---------- TAB 4: 15 GAME SERU ----------
with tabs[4]:
    st.subheader(tr(
        "Pusat 15 Game Aksi & Strategi SPAB (5 Game per Tingkatan)",
        "15 SPAB Action & Strategy Games (5 Games per Level)",
        "SPABアクション＆戦略ゲーム15選（各学年5種類）"
    ))

    tingkatan = st.radio(
        tr("Pilih Tingkatan Sekolah", "Select School Level", "学年を選択"),
        [
            tr("SD (5 Game)", "Elementary (5 Games)", "小学生（5ゲーム）"),
            tr("SMP (5 Game)", "Junior High (5 Games)", "中学生（5ゲーム）"),
            tr("SMA (5 Game)", "High School (5 Games)", "高校生（5ゲーム）")
        ],
        horizontal=True
    )

    if tingkatan.startswith("SD") or tingkatan.startswith("Elementary") or tingkatan.startswith("小学生"):
        game_sd = st.selectbox(
            tr("Pilih Game SD (1 dari 5)", "Choose Elementary Game (1 of 5)", "小学生ゲームを選択（全5種）"),
            [
                tr("1. Kejaran Tsunami & Reruntuhan (Escape Dash)", "1. Tsunami & Debris Chase (Escape Dash)", "1. 津波・がれき追跡ダッシュ"),
                tr("2. Block Blast Jalur Evakuasi Aman", "2. Evacuation Path Block Blast", "2. 避難経路ブロックブラスト"),
                tr("3. Sprint Tas Siaga Sebelum Sirine", "3. Emergency Bag Sprint Before Siren", "3. サイレン前の防災バッグ競争"),
                tr("4. Refleks Lindungi Kepala (Drop-Cover-Hold)", "4. Protect Head Reflex (Drop-Cover-Hold)", "4. 頭を守る反射アクション"),
                tr("5. Rute Rambu Evakuasi Menuju Titik Kumpul", "5. Evacuation Sign Route to Assembly Point", "5. 避難場所への標識ルート")
            ]
        )
        st.markdown('<div class="arena-box">', unsafe_allow_html=True)

        if game_sd.startswith("1."):
            if "sd1_pos" not in st.session_state: st.session_state.sd1_pos = 1
            if "sd1_zom" not in st.session_state: st.session_state.sd1_zom = 0
            st.markdown(f"#### {game_sd}")
            st.write(tr("Materi: Saat gempa/tsunami, bergerak cepat ke titik aman dan jangan berhenti mengambil barang.", "Lesson: Move quickly to safety during earthquake/tsunami and never stop for belongings.", "学習：地震・津波時は荷物に構わず安全な場所へ素早く移動しましょう。"))
            c1, c2 = st.columns(2)
            c1.metric(tr("Posisi Kamu", "Your Position", "あなたの位置"), f"{st.session_state.sd1_pos}/10")
            c2.metric(tr("Tekanan Bahaya", "Hazard Pressure", "危険の接近度"), f"{st.session_state.sd1_zom}/10")
            b1, b2, b3 = st.columns(3)
            if b1.button(tr("Evakuasi Cepat (+2)", "Evacuate Fast (+2)", "素早く避難 (+2)")):
                st.session_state.sd1_pos = min(10, st.session_state.sd1_pos + 2)
                st.session_state.sd1_zom = min(10, st.session_state.sd1_zom + random.choice([1, 2]))
            if b2.button(tr("Berhenti Ambil Mainan", "Stop for Toy", "おもちゃを拾う")):
                st.session_state.sd1_zom = min(10, st.session_state.sd1_zom + 3)
            if b3.button(tr("Ulangi Game", "Restart", "リセット")):
                st.session_state.sd1_pos, st.session_state.sd1_zom = 1, 0
            if st.session_state.sd1_pos >= 10 and st.session_state.sd1_zom < 10:
                st.success(tr("Selamat! Kamu tiba di titik kumpul aman.", "Safe! You reached the assembly point.", "避難成功！安全な避難場所へ到着しました。"))
            elif st.session_state.sd1_zom >= st.session_state.sd1_pos:
                st.error(tr("Bahaya mendekat! Prioritaskan keselamatan, bukan barang.", "Hazard closing in! Prioritize safety over items.", "危険が迫りました！物より安全を優先しましょう。"))

        elif game_sd.startswith("2."):
            if "sd2_grid" not in st.session_state:
                st.session_state.sd2_grid = [[True]*3 for _ in range(3)]
            st.markdown(f"#### {game_sd}")
            st.write(tr("Materi: Singkirkan blok penghalang agar jalur evakuasi terbuka.", "Lesson: Clear obstacle blocks so the evacuation route opens.", "学習：避難経路が開通するよう障害ブロックを取り除きましょう。"))
            for r in range(3):
                cols = st.columns(3)
                for c in range(3):
                    lbl = f"BLOK {r+1}-{c+1}" if st.session_state.sd2_grid[r][c] else f"BERSIH {r+1}-{c+1}"
                    if cols[c].button(lbl, key=f"sd2_{r}_{c}", use_container_width=True):
                        st.session_state.sd2_grid[r][c] = False
                        st.rerun()
            left_blocks = sum(sum(row) for row in st.session_state.sd2_grid)
            st.progress((9 - left_blocks) / 9)
            if left_blocks == 0:
                st.success(tr("Jalur evakuasi terbuka penuh!", "Evacuation route fully cleared!", "避難経路が完全に開通しました！"))
            if st.button(tr("Reset Blok", "Reset Blocks", "ブロックを戻す")):
                st.session_state.sd2_grid = [[True]*3 for _ in range(3)]
                st.rerun()

        elif game_sd.startswith("3."):
            st.markdown(f"#### {game_sd}")
            st.write(tr("Materi: Pilih perlengkapan penting untuk Tas Siaga Bencana.", "Lesson: Select essential supplies for the Emergency Bag.", "学習：防災バッグに必要な重要アイテムを選びましょう。"))
            picks = st.multiselect(
                tr("Pilih maksimal 3 item:", "Pick up to 3 items:", "最大3つ選択："),
                [tr("Senter & Baterai", "Flashlight & Battery", "懐中電灯と電池"), tr("Air Minum", "Drinking Water", "飲料水"), tr("Peluit Darurat", "Emergency Whistle", "非常用ホイッスル"), tr("Mainan Besar", "Large Toy", "大きなおもちゃ")]
            )
            if st.button(tr("Periksa Tas Siaga", "Check Bag", "バッグを確認")):
                if tr("Mainan Besar", "Large Toy", "大きなおもちゃ") in picks:
                    st.error(tr("Mainan besar tidak diprioritaskan saat evakuasi darurat.", "Large toys are not prioritized in emergency evacuation.", "緊急避難では大きなおもちゃは優先しません。"))
                elif len(picks) >= 2:
                    st.success(tr("Perlengkapan darurat sudah tepat.", "Emergency supplies are well chosen.", "非常用グッズの選択は適切です。"))
                else:
                    st.warning(tr("Pilih minimal 2 perlengkapan utama.", "Select at least 2 essential items.", "重要なアイテムを2つ以上選んでください。"))

        elif game_sd.startswith("4."):
            st.markdown(f"#### {game_sd}")
            st.write(tr("Materi: Lindungi kepala dan berlindung saat guncangan gempa terjadi.", "Lesson: Protect your head and take cover when shaking starts.", "学習：揺れが始まったら頭を守り安全な場所へ避難しましょう。"))
            choice = st.radio(tr("Pilih tindakan saat gempa:", "Choose action during quake:", "地震時の行動を選択："), [
                tr("Merunduk, lindungi kepala & leher, berpegangan di bawah meja kokoh", "Drop, cover head/neck, and hold on under a sturdy desk", "机の下で頭と首を守り、脚をしっかり持つ"),
                tr("Berdiri di dekat jendela kaca besar", "Stand next to a large glass window", "大きなガラス窓の近くに立つ")
            ])
            if st.button(tr("Evaluasi Refleks", "Evaluate Reflex", "判断を確認")):
                if choice.startswith("Merunduk") or choice.startswith("Drop") or "机の下" in choice:
                    st.success(tr("Tepat! Langkah perlindungan diri sudah benar.", "Correct! Self-protection step is accurate.", "正解！身の守り方は適切です。"))
                else:
                    st.error(tr("Berisiko! Jauhi kaca dan benda mudah jatuh.", "Risky! Stay away from glass and falling objects.", "危険です！ガラスや落下物から離れましょう。"))

        else:
            if "sd5_step" not in st.session_state: st.session_state.sd5_step = 0
            st.markdown(f"#### {game_sd}")
            st.write(tr("Materi: Ikuti jalur evakuasi aman menuju titik kumpul tanpa berlari panik.", "Lesson: Follow safe evacuation paths to the assembly point calmly.", "学習：慌てず安全な避難経路を通って避難場所へ移動しましょう。"))
            steps = [
                tr("1. Ruang Kelas", "1. Classroom", "1. 教室"),
                tr("2. Koridor Jalur Aman", "2. Safe Corridor", "2. 安全な廊下"),
                tr("3. Tangga Darurat", "3. Emergency Stairs", "3. 非常階段"),
                tr("4. Titik Kumpul Lapangan", "4. Field Assembly Point", "4. 校庭の避難場所")
            ]
            st.progress((st.session_state.sd5_step + 1) / len(steps))
            st.info(steps[st.session_state.sd5_step])
            c1, c2 = st.columns(2)
            if c1.button(tr("Maju ke Titik Berikutnya", "Next Point", "次の地点へ")):
                st.session_state.sd5_step = min(len(steps) - 1, st.session_state.sd5_step + 1)
                st.rerun()
            if c2.button(tr("Ulangi Rute", "Reset Route", "ルートを戻す")):
                st.session_state.sd5_step = 0
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    elif tingkatan.startswith("SMP") or tingkatan.startswith("Junior") or tingkatan.startswith("中学生"):
        game_smp = st.selectbox(
            tr("Pilih Game SMP (1 dari 5)", "Choose Junior High Game (1 of 5)", "中学生ゲームを選択（全5種）"),
            [
                tr("1. Menghindar dari Asap Koridor (Hazard Chase)", "1. Evade Corridor Smoke (Hazard Chase)", "1. 廊下の煙から脱出"),
                tr("2. Block Blast Bersihkan Penghalang Jalur", "2. Block Blast Clear Path Obstacles", "2. 経路障害ブロックブラスト"),
                tr("3. Prosedur Pemadaman APAR", "3. Fire Extinguisher Procedure", "3. 消火器使用手順"),
                tr("4. Audit Bahaya Ruang Sekolah", "4. School Room Hazard Audit", "4. 校内危険箇所監査"),
                tr("5. Pertolongan Pertama Dasar (P3K)", "5. Basic First Aid Response", "5. 基本応急処置")
            ]
        )
        st.markdown('<div class="arena-box">', unsafe_allow_html=True)

        if game_smp.startswith("1."):
            if "smp1_dist" not in st.session_state: st.session_state.smp1_dist = 100
            st.markdown(f"#### {game_smp}")
            st.write(tr("Materi: Bergerak rendah di bawah asap dan menuju pintu keluar aman.", "Lesson: Stay low beneath smoke and head toward a safe exit.", "学習：煙の下を低い姿勢で進み、安全な出口へ向かいましょう。"))
            st.metric(tr("Jarak ke Pintu Keluar", "Distance to Exit", "出口までの距離"), f"{st.session_state.smp1_dist} m")
            col1, col2, col3 = st.columns(3)
            if col1.button(tr("Bergerak Rendah (-35m)", "Move Low (-35m)", "低い姿勢で進む (-35m)")):
                st.session_state.smp1_dist = max(0, st.session_state.smp1_dist - 35)
            if col2.button(tr("Berdiri di Asap (+20m)", "Stand in Smoke (+20m)", "煙の中で立つ (+20m)")):
                st.session_state.smp1_dist = min(120, st.session_state.smp1_dist + 20)
            if col3.button(tr("Reset", "Reset", "リセット")):
                st.session_state.smp1_dist = 100
            if st.session_state.smp1_dist == 0:
                st.success(tr("Berhasil keluar dengan selamat!", "Exited safely!", "安全に脱出しました！"))

        elif game_smp.startswith("2."):
            if "smp2_blocks" not in st.session_state:
                st.session_state.smp2_blocks = [True]*6
            st.markdown(f"#### {game_smp}")
            st.write(tr("Materi: Bersihkan blok penghalang akses evakuasi.", "Lesson: Clear blocks obstructing evacuation access.", "学習：避難アクセスを塞ぐブロックを消去しましょう。"))
            cols = st.columns(6)
            for idx in range(6):
                lbl = "BLOK" if st.session_state.smp2_blocks[idx] else "AMAN"
                if cols[idx].button(lbl, key=f"smp2_{idx}", use_container_width=True):
                    st.session_state.smp2_blocks[idx] = False
                    st.rerun()
            cleared = st.session_state.smp2_blocks.count(False)
            st.progress(cleared / 6)
            if cleared == 6:
                st.success(tr("Seluruh jalur evakuasi terbuka!", "All evacuation paths cleared!", "すべての避難経路が開通しました！"))

        elif game_smp.startswith("3."):
            st.markdown(f"#### {game_smp}")
            st.write(tr("Materi: Arahkan APAR ke pangkal api sesuai SOP pemadaman awal.", "Lesson: Aim extinguisher at the base of the fire per initial response SOP.", "学習：初期消火の手順に従い、火元に向けて消火器を使用しましょう。"))
            step = st.radio(tr("Target semprotan APAR:", "Aim extinguisher at:", "消火器の噴射対象："), [
                tr("Pangkal api", "Base of the fire", "火元"),
                tr("Asap di atas plafon", "Smoke near ceiling", "天井付近の煙")
            ])
            if st.button(tr("Uji Tindakan APAR", "Test Action", "手順を確認")):
                if step.startswith("Pangkal") or step.startswith("Base") or "火元" in step:
                    st.success(tr("Tepat! Mengarah ke pangkal api.", "Correct! Aimed at the base of the fire.", "正解！火元を狙っています。"))
                else:
                    st.error(tr("Kurang tepat! Arahkan ke pangkal api.", "Incorrect! Aim at the base of the fire.", "不適切です！火元を狙いましょう。"))

        elif game_smp.startswith("4."):
            st.markdown(f"#### {game_smp}")
            st.write(tr("Materi: Kenali potensi bahaya fisik di lingkungan sekolah.", "Lesson: Identify physical hazards in the school environment.", "学習：学校環境における物理的な危険を特定しましょう。"))
            opts = st.multiselect(
                tr("Pilih potensi bahaya:", "Select hazards:", "危険箇所を選択："),
                [tr("Rak tinggi tidak terikat dinding", "Unsecured tall shelving", "壁に固定されていない高い棚"), tr("Kabel listrik terkelupas", "Exposed electrical wiring", "むき出しの配線"), tr("Jalur keluar bebas hambatan", "Clear exit path", "障害物のない出口経路")]
            )
            if st.button(tr("Verifikasi Audit", "Verify Audit", "監査を確認")):
                if tr("Jalur keluar bebas hambatan", "Clear exit path", "障害物のない出口経路") not in opts and len(opts) == 2:
                    st.success(tr("Audit bahaya akurat.", "Hazard audit accurate.", "危険監査は正確です。"))
                else:
                    st.warning(tr("Pilih tepat 2 potensi bahaya fisik.", "Select exactly 2 physical hazards.", "物理的な危険箇所を2つ選んでください。"))

        else:
            st.markdown(f"#### {game_smp}")
            st.write(tr("Materi: Penanganan awal cedera ringan sambil melapor ke petugas/guru.", "Lesson: Initial care for minor injury while reporting to staff/teachers.", "学習：教職員へ報告しながら軽傷の初期対応を行いましょう。"))
            aid = st.selectbox(tr("Kondisi: Siswa terkilir ringan", "Condition: Minor ankle sprain", "状況：軽い足首の捻挫"), [
                tr("Istirahatkan area cedera, beri kompres dingin, dan laporkan ke guru/tim P3K", "Rest injured area, apply cold compress, and report to teacher/first-aid team", "患部を安静にして冷やし、教員・救護班へ報告する"),
                tr("Memaksa berjalan jauh saat nyeri", "Force walking long distance in pain", "痛みがあるのに無理に歩かせる")
            ])
            if st.button(tr("Konfirmasi Penanganan", "Confirm Care", "対応を確認")):
                if aid.startswith("Istirahatkan") or aid.startswith("Rest") or "患部" in aid:
                    st.success(tr("Penanganan awal sesuai prosedur.", "Initial response follows proper procedure.", "初期対応は適切です。"))
                else:
                    st.error(tr("Hindari memaksa pergerakan pada bagian yang cedera.", "Avoid forcing movement on an injured limb.", "負傷部位を無理に動かさないでください。"))

        st.markdown('</div>', unsafe_allow_html=True)

    else:
        game_sma = st.selectbox(
            tr("Pilih Game SMA (1 dari 5)", "Choose High School Game (1 of 5)", "高校生ゲームを選択（全5種）"),
            [
                tr("1. Koordinasi Evakuasi Kelompok (Crisis Escape)", "1. Group Evacuation Coordination (Crisis Escape)", "1. グループ避難連携（危機脱出）"),
                tr("2. Block Blast Akses Logistik & Evakuasi", "2. Block Blast Logistics & Evacuation Access", "2. 物流・避難アクセス ブロックブラスト"),
                tr("3. Manajemen Informasi & Anti-Hoaks", "3. Information Management & Anti-Hoax", "3. 情報管理・デマ対策"),
                tr("4. Prioritas Anggaran Mitigasi Sekolah", "4. School Mitigation Budget Priority", "4. 学校防災予算の優先配分"),
                tr("5. Komando Posko Darurat Sekolah", "5. School Emergency Command Post", "5. 学校緊急対策本部コマンド")
            ]
        )
        st.markdown('<div class="arena-box">', unsafe_allow_html=True)

        if game_sma.startswith("1."):
            if "sma1_safe" not in st.session_state: st.session_state.sma1_safe = 50
            st.markdown(f"#### {game_sma}")
            st.write(tr("Materi: Pimpin evakuasi terkoordinasi dan perhatikan kelompok rentan.", "Lesson: Lead coordinated evacuation and support vulnerable groups.", "学習：連携した避難を指揮し、要配慮者を支援しましょう。"))
            st.metric(tr("Indeks Keselamatan Kelompok", "Group Safety Index", "グループ安全指数"), f"{st.session_state.sma1_safe}%")
            c1, c2, c3 = st.columns(3)
            if c1.button(tr("Koordinasi Evakuasi (+25%)", "Coordinate Evacuation (+25%)", "避難連携 (+25%)")):
                st.session_state.sma1_safe = min(100, st.session_state.sma1_safe + 25)
            if c2.button(tr("Aksi Terpisah (-30%)", "Uncoordinated Action (-30%)", "単独行動 (-30%)")):
                st.session_state.sma1_safe = max(0, st.session_state.sma1_safe - 30)
            if c3.button(tr("Reset", "Reset", "リセット")):
                st.session_state.sma1_safe = 50
            if st.session_state.sma1_safe >= 100:
                st.success(tr("Koordinasi evakuasi kelompok berhasil 100%!", "Group evacuation coordination 100% complete!", "グループ避難連携が100%完了しました！"))

        elif game_sma.startswith("2."):
            if "sma2_grid" not in st.session_state:
                st.session_state.sma2_grid = [True]*9
            st.markdown(f"#### {game_sma}")
            st.write(tr("Materi: Bersihkan blok hambatan pada grid akses sekolah.", "Lesson: Clear obstacle blocks on the school access grid.", "学習：学校アクセスグリッドの障害ブロックを消去しましょう。"))
            for r in range(3):
                cols = st.columns(3)
                for c in range(3):
                    i = r * 3 + c
                    lbl = "BLOK" if st.session_state.sma2_grid[i] else "TERBUKA"
                    if cols[c].button(lbl, key=f"sma2_{i}", use_container_width=True):
                        st.session_state.sma2_grid[i] = False
                        st.rerun()
            done = st.session_state.sma2_grid.count(False)
            st.progress(done / 9)
            if done == 9:
                st.success(tr("Seluruh akses grid terbuka!", "All grid access routes open!", "すべてのアクセス経路が開通しました！"))

        elif game_sma.startswith("3."):
            st.markdown(f"#### {game_sma}")
            st.write(tr("Materi: Verifikasi sumber informasi resmi sebelum menyebarkan pengumuman.", "Lesson: Verify official sources before sharing announcements.", "学習：情報を発信する前に公式情報源を確認しましょう。"))
            msg = st.radio(tr("Tindakan terhadap kabar darurat yang belum terverifikasi:", "Action on unverified emergency claim:", "未確認の緊急情報への対応："), [
                tr("Verifikasi ke pihak berwenang/posko sekolah lalu sampaikan informasi resmi", "Verify with authorities/school command then share official info", "関係機関・学校本部に確認してから公式情報を共有する"),
                tr("Membagikan ulang tanpa verifikasi", "Forward immediately without verification", "確認せずにすぐ転送する")
            ])
            if st.button(tr("Simpan Keputusan Komunikasi", "Submit Comms Decision", "広報判断を送信")):
                if msg.startswith("Verifikasi") or msg.startswith("Verify") or "関係機関" in msg:
                    st.success(tr("Keputusan komunikasi krisis tepat.", "Crisis communication decision is sound.", "危機広報の判断は適切です。"))
                else:
                    st.error(tr("Menyebarkan informasi belum terverifikasi dapat memicu kebingungan.", "Sharing unverified claims can cause confusion.", "未確認情報の拡散は混乱を招きます。"))

        elif game_sma.startswith("4."):
            st.markdown(f"#### {game_sma}")
            st.write(tr("Materi: Susun prioritas mitigasi risiko sekolah sesuai batas anggaran.", "Lesson: Prioritize school risk mitigation within budget limits.", "学習：予算内で学校リスク対策の優先順位を決めましょう。"))
            pts = st.slider(tr("Anggaran Mitigasi (Poin)", "Mitigation Budget (Points)", "対策予算（ポイント）"), 20, 100, 60, 10)
            picks = st.multiselect(tr("Pilih Program:", "Select Programs:", "プログラムを選択："), [
                tr("Jalur evakuasi & rambu (35 poin)", "Evacuation routes & signs (35 pts)", "避難経路・標識 (35点)"),
                tr("Audit keamanan struktur (35 poin)", "Structural safety audit (35 pts)", "構造安全監査 (35点)"),
                tr("Perlengkapan acara non-darurat (30 poin)", "Non-emergency event items (30 pts)", "非常時以外のイベント用品 (30点)")
            ])
            cost = (35 if tr("Jalur evakuasi & rambu (35 poin)", "Evacuation routes & signs (35 pts)", "避難経路・標識 (35点)") in picks else 0) + \
                   (35 if tr("Audit keamanan struktur (35 poin)", "Structural safety audit (35 pts)", "構造安全監査 (35点)") in picks else 0) + \
                   (30 if tr("Perlengkapan acara non-darurat (30 poin)", "Non-emergency event items (30 pts)", "非常時以外のイベント用品 (30点)") in picks else 0)
            if cost <= pts:
                st.success(tr(f"Alokasi sesuai anggaran ({cost}/{pts} poin).", f"Within budget ({cost}/{pts} pts).", f"予算内です（{cost}/{pts}ポイント）。"))
            else:
                st.error(tr(f"Melebihi anggaran ({cost}/{pts} poin).", f"Exceeds budget ({cost}/{pts} pts).", f"予算超過（{cost}/{pts}ポイント）。"))

        else:
            st.markdown(f"#### {game_sma}")
            st.write(tr("Materi: Sinkronkan fungsi evakuasi, pertolongan pertama, dan informasi posko.", "Lesson: Align evacuation, first aid, and command post information.", "学習：避難・救護・対策本部の情報を連携させましょう。"))
            unit = st.selectbox(tr("Pola Komando:", "Command Pattern:", "指揮体制："), [
                tr("Koordinasi terpadu antar-tim dan posko", "Integrated coordination across teams and command post", "各班と対策本部の統合連携"),
                tr("Menutup jalur komunikasi posko", "Closing command post communication", "対策本部の連絡網を遮断")
            ])
            if st.button(tr("Jalankan Arahan Posko", "Execute Command", "指揮を実行")):
                if unit.startswith("Koordinasi") or unit.startswith("Integrated") or "各班" in unit:
                    st.success(tr("Komando posko berjalan terstruktur.", "Command post operated in a structured manner.", "対策本部の指揮は体系的に機能しました。"))
                else:
                    st.error(tr("Komunikasi posko harus tetap aktif selama simulasi/darurat.", "Command post communication must stay active.", "訓練・緊急時は対策本部の連絡を維持する必要があります。"))

        st.markdown('</div>', unsafe_allow_html=True)

# ---------- TAB 5: ANALITIK LANJUTAN ----------
with tabs[5]:
    st.subheader(tr("Analitik Lanjutan & Simulator What-If", "Advanced Analytics & What-If Simulator", "高度分析・What-Ifシミュレーター"))
    col_w1, col_w2, col_w3 = st.columns(3)
    with col_w1:
        boost_evac = st.slider(tr("Tambah Jalur Evakuasi (%)", "Boost Evacuation Routes (%)", "避難経路整備率の増加 (%)"), 0, 30, 10)
    with col_w2:
        boost_drill = st.slider(tr("Tambah Simulasi Rutin (%)", "Boost Drill Coverage (%)", "避難訓練実施率の増加 (%)"), 0, 30, 15)
    with col_w3:
        boost_sign = st.slider(tr("Tambah Rambu & Titik Kumpul (%)", "Boost Signs & Assembly (%)", "標識・避難場所の増加 (%)"), 0, 30, 10)

    curr_avg = view["skor_kesiapsiagaan"].mean() if len(view) else 0.0
    proj_avg = min(100.0, curr_avg + (boost_evac * 0.35 + boost_drill * 0.40 + boost_sign * 0.25))

    m1, m2, m3 = st.columns(3)
    m1.metric(tr("Skor Saat Ini", "Current Score", "現在のスコア"), f"{curr_avg:.1f}")
    m2.metric(tr("Proyeksi Skor Baru", "Projected Score", "予測スコア"), f"{proj_avg:.1f}", f"+{proj_avg - curr_avg:.1f}")
    m3.metric(tr("Target Nasional", "National Target", "国家目標値"), "85.0", f"{proj_avg - 85.0:.1f}")

# ---------- TAB 6: WORKSPACE & ADMIN ----------
with tabs[6]:
    st.subheader(tr("Workspace, Simpan Tampilan & Kamus Data", "Workspace, Saved Views & Data Dictionary", "ワークスペース・表示保存・データ辞書"))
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
                st.success(tr(f"Tampilan '{view_name}' tersimpan.", f"View '{view_name}' saved.", f"表示「{view_name}」を保存しました。"))
        if st.session_state.saved_views:
            st.json(st.session_state.saved_views)

    with col_ws2:
        dict_df = pd.DataFrame([
            ("sekolah_terdata", tr("Jumlah sekolah terdata SPAB", "Schools recorded in SPAB", "SPAB登録学校数")),
            ("risiko_tinggi", tr("1 = Risiko tinggi, 0 = Standar", "1 = High risk, 0 = Standard", "1 = 高リスク、0 = 標準")),
            ("skor_kesiapsiagaan", tr("Indeks kesiapsiagaan (0-100)", "Preparedness index (0-100)", "防災準備指数 (0-100)"))
        ], columns=[tr("Kolom", "Column", "列名"), tr("Definisi", "Definition", "定義")])
        render_red_table(dict_df)

# ---------- TAB 7: PANDUAN ----------
with tabs[7]:
    st.subheader(tr("Panduan Dashboard SPAB", "SPAB Dashboard Guide", "SPABダッシュボードガイド"))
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
