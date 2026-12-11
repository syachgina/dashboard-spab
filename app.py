import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from datetime import datetime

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

# ---------- 2. TEMA MERAH & PUTIH (HITAM HANYA UNTUK TEKS MODE TERANG) ----------
if dark:
    # Mode Gelap: Dominan Merah Tua & Putih (Tanpa warna hitam)
    BG = "#1A0406"
    PANEL = "#2D080C"
    CARD_ALT = "#3D0C11"
    TEXT = "#FFFFFF"
    MUTED = "#FFD6DA"
    BORDER = "#8B1E28"
    RED = "#E60012"
    RED2 = "#B3000E"
    PLOT = "plotly_dark"
else:
    # Mode Terang: Dominan Putih & Merah, Hitam hanya untuk teks utama
    BG = "#FFFFFF"
    PANEL = "#FFF8F8"
    CARD_ALT = "#FFFFFF"
    TEXT = "#111111"       # Hitam khusus teks layar terang
    MUTED = "#4A4A4A"
    BORDER = "#F3C1C6"
    RED = "#D90012"
    RED2 = "#9E000D"
    PLOT = "plotly_white"

st.markdown(f"""
<style>
:root {{ color-scheme: {'dark' if dark else 'light'}; }}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
  background: {BG} !important;
  color: {TEXT} !important;
  font-family: 'Inter', 'Segoe UI', 'Hiragino Sans', sans-serif;
}}
html, body, [class*="css"], p, span, label, li, h1, h2, h3, h4, h5, h6,
[data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"],
[data-testid="stMetricLabel"], [data-testid="stMetricValue"],
[data-testid="stCaptionContainer"], .stSelectbox, .stRadio, .stCheckbox {{
  color: {TEXT} !important;
}}
[data-testid="stSidebar"] {{
  background: {PANEL} !important;
  border-right: 2px solid {BORDER} !important;
}}
[data-testid="stSidebar"] * {{
  color: {TEXT} !important;
}}
[data-testid="stMetric"] {{
  background: {CARD_ALT} !important;
  border: 1px solid {BORDER} !important;
  border-top: 4px solid {RED} !important;
  padding: 18px !important;
  border-radius: 14px !important;
  box-shadow: 0 6px 18px rgba(217, 0, 18, 0.08);
}}
[data-testid="stMetricLabel"] {{
  color: {MUTED} !important;
  font-weight: 600 !important;
  font-size: 0.9rem !important;
}}
[data-testid="stMetricValue"] {{
  color: {RED} !important;
  font-weight: 800 !important;
  font-size: 1.8rem !important;
}}
div[data-baseweb="select"] > div, .stTextInput input, .stNumberInput input,
.stTextArea textarea {{
  background: {CARD_ALT} !important;
  color: {TEXT} !important;
  border: 1px solid {BORDER} !important;
  border-radius: 10px !important;
}}
.stButton > button, .stDownloadButton > button {{
  background: linear-gradient(135deg, {RED}, {RED2}) !important;
  color: #FFFFFF !important;
  border: 0 !important;
  border-radius: 10px !important;
  font-weight: 700 !important;
  padding: 0.5rem 1rem !important;
  box-shadow: 0 4px 12px rgba(217, 0, 18, 0.22);
  transition: all 0.2s ease;
}}
.stButton > button:hover, .stDownloadButton > button:hover {{
  transform: translateY(-1px);
  box-shadow: 0 6px 16px rgba(217, 0, 18, 0.35);
}}
[data-testid="stExpander"] {{
  background: {CARD_ALT} !important;
  border: 1px solid {BORDER} !important;
  border-radius: 12px !important;
}}
.hero {{
  background: linear-gradient(120deg, {RED2} 0%, {RED} 65%, #FF4D5A 100%);
  color: #FFFFFF !important;
  padding: 28px 34px;
  border-radius: 18px;
  border: 2px solid #FFFFFF;
  box-shadow: 0 10px 28px rgba(217, 0, 18, 0.22);
  margin-bottom: 20px;
}}
.hero * {{ color: #FFFFFF !important; }}
.badge-white {{
  display: inline-block;
  background: #FFFFFF;
  color: {RED} !important;
  padding: 4px 12px;
  border-radius: 99px;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 1px;
}}
.kpi-card-custom {{
  background: {CARD_ALT};
  border: 1px solid {BORDER};
  border-left: 5px solid {RED};
  padding: 16px;
  border-radius: 12px;
  margin-bottom: 12px;
}}
div[data-testid="stTabs"] button {{
  color: {TEXT} !important;
  font-weight: 600 !important;
}}
div[data-testid="stTabs"] button[aria-selected="true"] {{
  color: {RED} !important;
  border-bottom: 3px solid {RED} !important;
  font-weight: 800 !important;
}}
</style>
""", unsafe_allow_html=True)

# ---------- 3. DATA & DATASET BAWAAN 38 PROVINSI ----------
DATA = Path(__file__).parent / "spab_demo_indonesia.csv"

@st.cache_data
def load_demo():
    if DATA.exists():
        return pd.read_csv(DATA)
    # Fallback lengkap 38 Provinsi jika file CSV tidak ditemukan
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

# ---------- 4. SIDEBAR FILTER & BOOKMARKS ----------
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
    <span style="font-size:12px; font-weight:700; opacity:0.95;">SPAB NATIONAL MONITORING</span>
  </div>
  <h1 style="margin:12px 0 6px; font-size:36px; font-weight:900; letter-spacing:-0.5px;">🏫 SPAB INDONESIA</h1>
  <div style="font-size:18px; font-weight:700;">
    {tr("Satuan Pendidikan Aman Bencana", "Safe School Disaster Preparedness", "災害に強い学校づくり (SPAB)")}
  </div>
  <div style="margin-top:8px; font-size:14px; opacity:0.95;">
    {tr("Platform terpadu pemantauan risiko bencana, peta satelit interaktif, kesiapsiagaan fasilitas sekolah, dan simulasi edukasi.",
        "Integrated platform for disaster risk monitoring, interactive satellite mapping, school safety readiness, and educational simulation.",
        "災害リスク監視、インタラクティブ衛星マップ、学校防災設備の整備状況、防災教育シミュレーションの統合プラットフォーム。")}
  </div>
</div>
""", unsafe_allow_html=True)

tabs = st.tabs([
    tr("📊 Ringkasan", "📊 Overview", "📊 概要"),
    tr("🛰️ Peta Satelit & Maps", "🛰️ Satellite & Maps", "🛰️ 衛星・地図マップ"),
    tr("📈 Analisis", "📈 Analytics", "📈 分析"),
    tr("🏫 Data Provinsi", "🏫 Province Data", "🏫 州別データ"),
    tr("🎮 Game Petualangan", "🎮 Adventure Games", "🎮 防災ゲーム"),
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
            color_continuous_scale=[[0, "#FFCDD2"], [0.5, "#E53935"], [1, RED2]],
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
            color_discrete_sequence=[RED, "#FF5252", "#FF8A80", "#B71C1C", "#D32F2F", "#FFCDD2"],
            title=tr("Komposisi Risiko Utama", "Main Hazard Composition", "主要災害リスクの構成")
        )
        st.plotly_chart(make_plot(fig_pie, 460), use_container_width=True)

# ---------- TAB 1: PETA SATELIT & ALA GOOGLE MAPS ----------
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

        # Pusat peta otomatis jika memilih 1 provinsi
        center_lat = mapdf["lat"].mean() if len(mapdf) == 1 else -2.5
        center_lon = mapdf["lon"].mean() if len(mapdf) == 1 else 118.0
        effective_zoom = 7 if len(mapdf) == 1 else zoom_level

        fig_map = go.Figure()

        for kat, color_hex, sz_mult in [
            (tr("Prioritas Tinggi (Merah)", "High Priority (Red)", "高優先度 (赤)"), RED, 1.15),
            (tr("Pemantauan Standar (Merah Muda)", "Standard Monitoring (Coral)", "標準監視 (ピンク)"), "#FF6B6B", 0.95)
        ]:
            sub = mapdf[mapdf["kategori_risiko"] == kat]
            if len(sub):
                fig_map.add_trace(go.Scattermapbox(
                    lat=sub["lat"],
                    lon=sub["lon"],
                    mode="markers+text" if show_labels else "markers",
                    name=kat,
                    text=sub["provinsi"],
                    textposition="top center",
                    textfont=dict(
                        size=11,
                        color="#FFFFFF" if ("Satelit" in map_mode or "Satellite" in map_mode or "衛星" in map_mode or dark) else "#111111"
                    ),
                    marker=go.scattermapbox.Marker(
                        size=(sub["sekolah_terdata"] / sub["sekolah_terdata"].max() * 24 + 10) * sz_mult,
                        color=color_hex,
                        opacity=0.9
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

        # Konfigurasi Tile Layer ala Google Maps & Satelit Esri tanpa perlu API Key
        if "Satelit" in map_mode or "Satellite" in map_mode or "衛星" in map_mode:
            mapbox_cfg = dict(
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
            mapbox_cfg = dict(
                style="carto-positron" if not dark else "carto-darkmatter",
                center=dict(lat=center_lat, lon=center_lon),
                zoom=effective_zoom
            )
        else:
            mapbox_cfg = dict(
                style="open-street-map",
                center=dict(lat=center_lat, lon=center_lon),
                zoom=effective_zoom
            )

        fig_map.update_layout(
            mapbox=mapbox_cfg,
            height=620,
            margin=dict(l=0, r=0, t=10, b=0),
            paper_bgcolor=CARD_ALT,
            legend=dict(
                yanchor="top", y=0.98, xanchor="left", x=0.01,
                bgcolor="rgba(255,255,255,0.9)" if not dark else "rgba(45,8,12,0.9)",
                font=dict(color="#111111" if not dark else "#FFFFFF")
            )
        )
        st.plotly_chart(fig_map, use_container_width=True)
    else:
        st.info(tr("Belum ada nama provinsi yang cocok dengan koordinat peta.", "No province names matched the map coordinates.", "地図座標に一致する州名がありません。"))

    st.info(tr(
        "💡 Tips Navigasi Peta: Gunakan scroll mouse untuk zoom in/out, klik dan tahan untuk menggeser lokasi, atau klik legenda di pojok kiri atas peta untuk menyaring kategori.",
        "💡 Map Navigation Tips: Use mouse scroll to zoom in/out, click and drag to pan, or click the legend in the top-left corner to toggle categories.",
        "💡 地図操作のヒント：マウスホイールで拡大・縮小、ドラッグで移動、左上の凡例クリックで表示切替が可能です。"
    ))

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
            color_discrete_sequence=[RED, "#FF5252", "#B71C1C", "#FF8A80", "#E57373", "#D32F2F"],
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

# ---------- TAB 4: GAME PETUALANGAN (SD / SMP / SMA + BAHASA JEPANG) ----------
with tabs[4]:
    st.subheader(tr("🎮 Petualangan Siaga SPAB (SD • SMP • SMA)", "🎮 SPAB Safety Adventures (Elementary • Junior • High School)", "🎮 SPAB防災アドベンチャー（小学生・中学生・高校生）"))
    level = st.radio(
        tr("Pilih Jenjang Pemain", "Select Player Level", "学年レベルを選択"),
        [
            tr("SD — Petualangan Siaga Cilik", "Elementary — Little Safety Adventure", "小学生 — ちびっこ防災アドベンチャー"),
            tr("SMP — Misi Evakuasi Sekolah", "Junior High — School Evacuation Mission", "中学生 — 学校避難ミッション"),
            tr("SMA — Komandan Tim Siaga", "High School — Safety Team Commander", "高校生 — 防災チーム司令官")
        ],
        horizontal=True
    )
    st.markdown("---")

    if level.startswith("SD") or level.startswith("Elementary") or level.startswith("小学生"):
        st.markdown(f"### 🧒 {tr('Level SD: Petualangan Siaga Cilik', 'Elementary Level: Little Safety Adventure', '小学生レベル：ちびっこ防災アドベンチャー')}")
        st.write(tr("Pilih 4 barang paling penting untuk dimasukkan ke dalam Tas Siaga Bencana!", "Select the 4 most important items to pack into your Emergency Bag!", "非常用持ち出し袋に入れる最も重要な4つのアイテムを選んでください！"))
