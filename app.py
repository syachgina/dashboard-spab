import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import random

st.set_page_config(page_title="SPAB Indonesia", page_icon="🏫", layout="wide")

# ---------- LANGUAGE ----------
with st.sidebar:
    lang = st.radio("Language / Bahasa", ["Indonesia", "English"], horizontal=True)
    dark = st.toggle("🌙 Dark mode / Mode gelap", value=False)
    st.divider()

ID = lang == "Indonesia"
def tr(id_text, en_text):
    return id_text if ID else en_text

# ---------- THEME: explicit foreground/background colors ----------
if dark:
    BG, PANEL, TEXT, MUTED, BORDER = "#120707", "#7F1111", "#FFFFFF", "#FFF1F1", "#B91C1C"
    RED, RED2, WHITE, BLACK = "#E00016", "#A80012", "#FFFFFF", "#090909"
    PLOT = "plotly_dark"
else:
    BG, PANEL, TEXT, MUTED, BORDER = "#FFF5F5", "#FFFFFF", "#171717", "#444444", "#F2B8BE"
    RED, RED2, WHITE, BLACK = "#D00018", "#A80012", "#FFFFFF", "#090909"
    PLOT = "plotly_white"

st.markdown(f"""
<style>
:root {{ color-scheme: {'dark' if dark else 'light'}; }}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
  background: {BG} !important; color: {TEXT} !important;
}}
html, body, [class*="css"], p, span, label, li, h1, h2, h3, h4, h5, h6,
[data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"],
[data-testid="stMetricLabel"], [data-testid="stMetricValue"],
[data-testid="stCaptionContainer"], .stSelectbox, .stRadio, .stCheckbox {{
  color: {TEXT} !important;
}}
[data-testid="stSidebar"] {{ background: {PANEL} !important; }}
[data-testid="stSidebar"] * {{ color: {TEXT} !important; }}
[data-testid="stMetric"] {{
  background: {PANEL} !important; border: 1px solid {BORDER} !important;
  padding: 16px !important; border-radius: 15px !important;
  box-shadow: 0 4px 16px rgba(120,0,0,.07);
}}
[data-testid="stMetricLabel"] {{ color: {MUTED} !important; }}
[data-testid="stMetricValue"] {{ color: {RED} !important; font-weight: 800 !important; }}
div[data-baseweb="select"] > div, .stTextInput input, .stNumberInput input,
.stTextArea textarea {{ background: {PANEL} !important; color: {TEXT} !important; }}
.stButton > button, .stDownloadButton > button {{
  background: {RED} !important; color: #FFFFFF !important;
  border: 0 !important; border-radius: 10px !important; font-weight: 700 !important;
}}
.stButton > button:hover, .stDownloadButton > button:hover {{
  background: {RED2} !important; color: #FFFFFF !important;
}}
[data-testid="stExpander"] {{ background: {PANEL} !important; border: 1px solid {BORDER} !important; border-radius: 12px !important; }}
[data-testid="stDataFrame"], [data-testid="stTable"] {{ background: {PANEL} !important; }}
.hero {{
  background: linear-gradient(115deg, {RED2}, {RED}, #E85D5D);
  color: #FFFFFF !important; padding: 26px 30px; border-radius: 18px;
  box-shadow: 0 8px 24px rgba(150,0,0,.18); margin-bottom: 18px;
}}
.hero * {{ color: #FFFFFF !important; }}
.small-note {{ color: {MUTED} !important; font-size: .88rem; }}
.pill {{ display:inline-block; background:{RED}; color:#fff; padding:5px 11px; border-radius:99px; font-size:12px; }}
div[data-testid="stTabs"] button {{ color: {TEXT} !important; }}
div[data-testid="stTabs"] button[aria-selected="true"] {{ color: {RED} !important; border-bottom-color:{RED} !important; }}
</style>
""", unsafe_allow_html=True)

# ---------- DATA ----------
DATA = Path(__file__).parent / "spab_demo_indonesia.csv"

@st.cache_data
def load_demo():
    if DATA.exists():
        return pd.read_csv(DATA)
    return pd.DataFrame(columns=[
        "provinsi","wilayah","sekolah_terdata","risiko_utama","risiko_tinggi",
        "jalur_evakuasi_pct","titik_kumpul_pct","rambu_pct","simulasi_pct","skor_kesiapsiagaan"
    ])

demo = load_demo()
st.sidebar.title(tr("⚙️ Filter SPAB", "⚙️ SPAB Filters"))
uploaded = st.sidebar.file_uploader(tr("Unggah data SPAB (CSV)", "Upload SPAB data (CSV)"), type=["csv"])
try:
    df = pd.read_csv(uploaded) if uploaded is not None else demo.copy()
except Exception as exc:
    st.error(f"CSV error: {exc}")
    st.stop()

required = ["provinsi"]
if not all(c in df.columns for c in required):
    st.error(tr("CSV wajib memiliki kolom 'provinsi'.", "CSV must contain a 'provinsi' column."))
    st.stop()

# Fill optional columns so charts don't crash on partial uploads
defaults = {
    "wilayah":"Tidak diketahui", "sekolah_terdata":0, "risiko_utama":"Belum diisi",
    "risiko_tinggi":0, "jalur_evakuasi_pct":0, "titik_kumpul_pct":0,
    "rambu_pct":0, "simulasi_pct":0, "skor_kesiapsiagaan":0
}
for col, val in defaults.items():
    if col not in df.columns:
        df[col] = val
for col in ["sekolah_terdata","risiko_tinggi","jalur_evakuasi_pct","titik_kumpul_pct","rambu_pct","simulasi_pct","skor_kesiapsiagaan"]:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

provinces = ["Seluruh Indonesia"] + sorted(df["provinsi"].dropna().astype(str).unique().tolist())
province = st.sidebar.selectbox(tr("Pilih provinsi", "Select province"), provinces)
regions = ["Semua kawasan"] + sorted(df["wilayah"].dropna().astype(str).unique().tolist())
region = st.sidebar.selectbox(tr("Pilih kawasan", "Select region"), regions)
view = df.copy()
if province != "Seluruh Indonesia":
    view = view[view["provinsi"].astype(str) == province]
if region != "Semua kawasan":
    view = view[view["wilayah"].astype(str) == region]

st.markdown(f"""
<div class="hero">
  <div style="font-size:13px;letter-spacing:2px;font-weight:700">INDONESIA • SCHOOL SAFETY</div>
  <h1 style="margin:8px 0 4px;font-size:34px">🏫 SPAB INDONESIA</h1>
  <div style="font-size:16px">{tr("Satuan Pendidikan Aman Bencana", "Safe School Disaster Preparedness")}</div>
  <div style="margin-top:12px;font-size:13px;opacity:.95">{tr("Monitoring risiko, fasilitas keselamatan, dan kesiapsiagaan sekolah di seluruh provinsi.", "Monitoring hazards, safety facilities, and school preparedness across all provinces.")}</div>
</div>
""", unsafe_allow_html=True)

if df.empty:
    st.warning(tr("Data belum tersedia. Periksa file spab_demo_indonesia.csv atau unggah CSV.", "No data available. Check spab_demo_indonesia.csv or upload a CSV."))

tabs = st.tabs([
    tr("📊 Ringkasan", "📊 Overview"),
    tr("🗺️ Peta Risiko", "🗺️ Risk Map"),
    tr("📈 Analisis", "📈 Analytics"),
    tr("🏫 Data Provinsi", "🏫 Province Data"),
    tr("🎮 Game Petualangan", "🎮 Adventure Games"),
    tr("🧠 Analitik Lanjutan", "🧠 Advanced Analytics"),
    tr("🧰 Workspace & Admin", "🧰 Workspace & Admin"),
    tr("📘 Panduan", "📘 Guide")
])

# Province centroid coordinates, for visualization only (not hazard measurements)
coords = {
"Aceh":(4.7,96.7),"Sumatera Utara":(2.2,99.0),"Sumatera Barat":(-0.7,100.5),"Riau":(0.5,101.8),
"Jambi":(-1.6,103.6),"Sumatera Selatan":(-3.2,104.2),"Bengkulu":(-3.8,102.3),"Lampung":(-4.9,105.0),
"Kepulauan Bangka Belitung":(-2.2,106.1),"Kepulauan Riau":(3.9,108.2),"DKI Jakarta":(-6.2,106.8),
"Jawa Barat":(-6.9,107.6),"Jawa Tengah":(-7.2,110.1),"DI Yogyakarta":(-7.8,110.4),"Jawa Timur":(-7.7,112.5),
"Banten":(-6.4,106.1),"Bali":(-8.4,115.2),"Nusa Tenggara Barat":(-8.6,117.4),
"Nusa Tenggara Timur":(-9.2,123.5),"Kalimantan Barat":(0.0,110.0),"Kalimantan Tengah":(-1.6,113.5),
"Kalimantan Selatan":(-3.0,115.4),"Kalimantan Timur":(0.5,116.4),"Kalimantan Utara":(3.0,116.2),
"Sulawesi Utara":(1.3,124.9),"Sulawesi Tengah":(-1.4,121.4),"Sulawesi Selatan":(-3.7,119.9),
"Sulawesi Tenggara":(-4.0,122.0),"Gorontalo":(0.6,123.0),"Sulawesi Barat":(-2.5,119.3),
"Maluku":(-3.2,130.0),"Maluku Utara":(1.5,127.8),"Papua":(-4.3,138.5),
"Papua Barat":(-1.3,133.8),"Papua Selatan":(-7.5,139.5),"Papua Tengah":(-3.5,136.5),
"Papua Pegunungan":(-4.0,139.0),"Papua Barat Daya":(-0.8,131.3)
}
def make_plot(fig, height=420):
    fig.update_layout(template=PLOT, height=height, margin=dict(l=10,r=10,t=45,b=10),
                      paper_bgcolor=PANEL, plot_bgcolor=PANEL, font=dict(color=TEXT),
                      title_font=dict(color=TEXT))
    return fig

with tabs[0]:
    st.subheader(tr("Ringkasan nasional", "National overview"))
    c1,c2,c3,c4 = st.columns(4)
    c1.metric(tr("Provinsi ditampilkan","Provinces shown"), f"{view.provinsi.nunique()}/38")
    c2.metric(tr("Sekolah terdata*","Schools recorded*"), f"{int(view.sekolah_terdata.sum()):,}")
    c3.metric(tr("Skor kesiapsiagaan*","Preparedness score*"), f"{view.skor_kesiapsiagaan.mean():.1f}/100" if len(view) else "0")
    c4.metric(tr("Cakupan simulasi*","Drill coverage*"), f"{view.simulasi_pct.mean():.1f}%" if len(view) else "0%")
    st.caption(tr("*Angka mengikuti data yang dimuat. Data bawaan bersifat sintetis/demonstrasi, bukan statistik resmi.",
                  "*Figures reflect the loaded dataset. Built-in values are synthetic/demo data, not official statistics."))
    left,right = st.columns(2)
    with left:
        st.plotly_chart(make_plot(px.bar(view.sort_values("skor_kesiapsiagaan"), x="skor_kesiapsiagaan", y="provinsi",
            orientation="h", color_discrete_sequence=[RED], title=tr("Skor kesiapsiagaan per provinsi","Preparedness score by province"))), use_container_width=True)
    with right:
        risk = view.groupby("risiko_utama", dropna=False).size().reset_index(name="jumlah")
        st.plotly_chart(make_plot(px.pie(risk, names="risiko_utama", values="jumlah", hole=.58,
            color_discrete_sequence=[RED,"#F59E0B","#555555","#FCA5A5","#9CA3AF"],
            title=tr("Komposisi risiko utama","Main hazard composition"))), use_container_width=True)
    with st.expander(tr("Lihat catatan data", "View data notes"), expanded=False):
        st.write(tr("Data contoh hanya untuk demonstrasi antarmuka. Jangan gunakan untuk menetapkan tingkat bahaya atau kebijakan.",
                    "Sample data is for interface demonstration only. Do not use it to determine hazard levels or policy."))

with tabs[1]:
    st.subheader(tr("Peta interaktif Indonesia", "Interactive map of Indonesia"))
    st.write(tr("Pilih provinsi pada peta untuk meninjau indikator pada dataset.", "Select a province on the map to inspect dataset indicators."))
    mapdf = view.copy()
    mapdf["lat"] = mapdf["provinsi"].map(lambda x: coords.get(str(x), (None,None))[0])
    mapdf["lon"] = mapdf["provinsi"].map(lambda x: coords.get(str(x), (None,None))[1])
    mapdf = mapdf.dropna(subset=["lat","lon"])
    if len(mapdf):
        mapdf["level"] = mapdf["risiko_tinggi"].apply(lambda x: tr("Indikator tinggi (data)", "High indicator (data)") if x >= 1 else tr("Indikator lainnya (data)", "Other indicator (data)"))
        fig = px.scatter_geo(mapdf, lat="lat", lon="lon", hover_name="provinsi",
            hover_data={"risiko_utama":True,"risiko_tinggi":True,"skor_kesiapsiagaan":True,"lat":False,"lon":False},
            color="level", size="sekolah_terdata", size_max=24,
            color_discrete_map={tr("Indikator tinggi (data)", "High indicator (data)"):RED,
                                tr("Indikator lainnya (data)", "Other indicator (data)"):"#F4A6A6"},
            scope="asia", projection="natural earth",
            title=tr("Sebaran indikator provinsi (bukan peta resmi bahaya)", "Provincial indicator distribution (not an official hazard map)"))
        fig.update_geos(fitbounds="locations", visible=True, showcountries=True, countrycolor="#888888",
                        showland=True, landcolor="#F2EAEA" if not dark else "#333333",
                        showocean=True, oceancolor=BG, lataxis_range=[-12,8], lonaxis_range=[94,142])
        st.plotly_chart(make_plot(fig, 600), use_container_width=True)
    else:
        st.info(tr("Belum ada nama provinsi yang cocok dengan titik peta.", "No province names matched the map coordinates."))
    st.warning(tr("Penting: titik dan warna peta menggambarkan kolom indikator dalam CSV. Data demo bukan pemetaan bahaya faktual. Untuk peta rawan resmi, unggah data terverifikasi dari BNPB/BMKG/PVMBG atau instansi berwenang.",
                  "Important: map points and colors visualize indicator columns in the CSV. Demo data is not a factual hazard map. Upload verified data from BNPB/BMKG/PVMBG or authorized agencies for official hazard mapping."))

with tabs[2]:
    st.subheader(tr("Analisis kesiapsiagaan", "Preparedness analytics"))
    components = pd.DataFrame({
        tr("Komponen","Component"): [tr("Jalur evakuasi","Evacuation routes"),tr("Titik kumpul","Assembly points"),tr("Rambu","Safety signs"),tr("Simulasi","Drills")],
        tr("Cakupan (%)","Coverage (%)"): [view[c].mean() for c in ["jalur_evakuasi_pct","titik_kumpul_pct","rambu_pct","simulasi_pct"]]
    })
    a,b = st.columns(2)
    with a:
        st.plotly_chart(make_plot(px.bar(components, x=tr("Komponen","Component"), y=tr("Cakupan (%)","Coverage (%)"),
            color_discrete_sequence=[RED], range_y=[0,100], text_auto=".1f",
            title=tr("Cakupan komponen SPAB","SPAB component coverage"))), use_container_width=True)
    with b:
        st.plotly_chart(make_plot(px.scatter(view, x="risiko_tinggi", y="skor_kesiapsiagaan",
            size="sekolah_terdata", color="risiko_utama", hover_name="provinsi",
            title=tr("Indikator risiko dan kesiapsiagaan","Risk indicator vs preparedness"))), use_container_width=True)
    st.dataframe(components, use_container_width=True, hide_index=True)

with tabs[3]:
    st.subheader(tr("Direktori provinsi", "Province directory"))
    st.dataframe(view, use_container_width=True, hide_index=True)
    st.download_button(tr("⬇️ Unduh data CSV", "⬇️ Download CSV data"),
        view.to_csv(index=False).encode("utf-8"), "spab_indonesia.csv", "text/csv")

# ---------- PLAYABLE SPAB GAMES: SD / SMP / SMA ----------
with tabs[4]:
    st.subheader(tr("🎮 Petualangan Siaga SPAB", "🎮 SPAB Safety Adventures"))
    st.caption(tr("Pilih jenjang. Setiap game memakai mekanik interaktif, bukan hanya kuis.",
                  "Choose a school level. Each game uses interactive mechanics, not just quizzes."))
    level = st.radio(tr("Jenjang pemain", "Player level"),
                     ["SD — Petualangan Siaga Cilik", "SMP — Misi Evakuasi Sekolah",
                      "SMA — Komandan Tim Siaga"], horizontal=False)
    st.markdown("---")

    # SD: inventory scavenger hunt
    if level.startswith("SD"):
        st.markdown("### 🧒 Level SD: Petualangan Siaga Cilik")
        st.write(tr("Bantu karakter menyiapkan tas siaga. Pilih barang penting sebelum berangkat ke titik kumpul.",
                    "Help the character prepare an emergency bag. Select essential items before going to the assembly point."))
        essential = {"Air minum": "💧", "Senter": "🔦", "Kotak P3K": "🩹", "Peluit": "📣"}
        distractors = {"Boneka besar": "🧸", "Konsol game": "🎮", "Vas kaca": "🏺", "Sepatu roda": "🛼"}
        if "sd_bag" not in st.session_state:
            st.session_state.sd_bag = []
        if "sd_done" not in st.session_state:
            st.session_state.sd_done = False
        st.markdown("#### 🎒 Tas siaga — pilih benda")
        cols = st.columns(4)
        for i, (item, emoji) in enumerate({**essential, **distractors}.items()):
            with cols[i % 4]:
                if st.button(f"{emoji}\n{item}", key=f"sd_item_{item}", use_container_width=True):
                    if item not in st.session_state.sd_bag:
                        st.session_state.sd_bag.append(item)
        st.write(tr("Isi tas:", "Bag contents:"), ", ".join(st.session_state.sd_bag) if st.session_state.sd_bag else "—")
        if st.button(tr("Periksa tas siaga", "Check emergency bag"), type="primary"):
            score = sum(x in essential for x in st.session_state.sd_bag) * 20
            score -= sum(x in distractors for x in st.session_state.sd_bag) * 10
            st.session_state.sd_score = max(0, min(100, score))
            st.session_state.sd_done = True
        if st.session_state.sd_done:
            st.metric(tr("Skor persiapan", "Preparation score"), f"{st.session_state.get('sd_score',0)}/80")
            if all(x in st.session_state.sd_bag for x in essential) and not any(x in st.session_state.sd_bag for x in distractors):
                st.success(tr("🏅 Pahlawan Siaga! Tasmu berisi semua perlengkapan utama.", "🏅 Safety Hero! Your bag has all key supplies."))
            else:
                st.info(tr("Periksa kembali: prioritaskan air minum, senter, P3K, dan peluit. Hindari benda berat/pecah belah.",
                           "Review your choices: prioritize water, flashlight, first aid, and whistle. Avoid heavy or breakable items."))
        st.markdown("#### 🌎 Level 2 — Gempa di kelas")
        st.write(tr("Layar bergetar! Pilih tempat perlindungan yang aman.", "The room shakes! Choose a safe shelter."))
        shelter = st.radio(tr("Ke mana karakter harus bergerak?", "Where should the character move?"),
                           [tr("Di bawah meja kokoh, lindungi kepala", "Under a sturdy desk, protect head"),
                            tr("Dekat jendela kaca", "Near the glass window"),
                            tr("Ke tangga saat guncangan", "To the stairs during shaking")],
                           key="sd_shelter")
        if st.button(tr("Arahkan karakter", "Move character"), key="sd_move"):
            if shelter.startswith("Di bawah") or shelter.startswith("Under"):
                st.success(tr("🛡️ Tepat! Karakter berlindung dan berpegangan sampai guncangan berhenti.",
                              "🛡️ Correct! The character takes cover and holds on until shaking stops."))
            else:
                st.error(tr("Bahaya! Jauhi kaca dan jangan berlari saat guncangan. Coba lagi.", "Danger! Stay away from glass and don't run during shaking. Try again."))
        st.markdown("#### 🟢 Level 3 — Ikuti jalur evakuasi")
        if "sd_step" not in st.session_state: st.session_state.sd_step = 0
        route = ["Kelas", "Koridor aman", "Pintu keluar", "Lapangan / titik kumpul"]
        st.progress(st.session_state.sd_step / 3)
        st.markdown(" ➜ ".join("📍 "+x for x in route))
        a,b = st.columns(2)
        with a:
            if st.button(tr("Berjalan mengikuti rambu ➜", "Walk following signs ➜"), key="sd_route"):
                st.session_state.sd_step = min(3, st.session_state.sd_step+1)
        with b:
            if st.button(tr("Ulangi jalur", "Reset route"), key="sd_reset"):
                st.session_state.sd_step = 0
        if st.session_state.sd_step == 3:
            st.success(tr("🏅 Berhasil tiba di titik kumpul. Berjalan tertib, jangan berlari.", "🏅 You reached the assembly point. Walk calmly; do not run."))

    # SMP: click-to-investigate hazards and choose evacuation route
    elif level.startswith("SMP"):
        st.markdown("### 🕵️ Level SMP: Misi Evakuasi Sekolah")
        st.write(tr("Jelajahi area sekolah. Tandai objek yang berbahaya sebelum simulasi evakuasi dimulai.",
                    "Explore the school. Flag hazards before the evacuation drill begins."))
        hazards = {
            "Laboratorium IPA": ["Botol bahan kimia tidak berlabel", "Lemari tinggi tidak terikat", "Meja tertata rapi"],
            "Perpustakaan": ["Rak buku berat tidak dipasang ke dinding", "Jalur keluar terhalang kardus", "Pintu darurat bebas hambatan"],
            "Kantin": ["Kabel listrik terkelupas dekat air", "Tabung LPG tidak aman", "Tempat sampah tertutup"]
        }
        correct_hazards = {"Botol bahan kimia tidak berlabel","Lemari tinggi tidak terikat",
                           "Rak buku berat tidak dipasang ke dinding","Jalur keluar terhalang kardus",
                           "Kabel listrik terkelupas dekat air","Tabung LPG tidak aman"}
        if "smp_found" not in st.session_state: st.session_state.smp_found = []
        for room, objects in hazards.items():
            with st.expander("🏫 "+room, expanded=True):
                cols = st.columns(3)
                for i,obj in enumerate(objects):
                    with cols[i]:
                        if st.button("🔎 "+obj, key=f"smp_{room}_{i}", use_container_width=True):
                            if obj not in st.session_state.smp_found:
                                st.session_state.smp_found.append(obj)
        found = len(set(st.session_state.smp_found) & correct_hazards)
        st.metric(tr("Risiko ditemukan", "Hazards found"), f"{found}/6")
        st.progress(found/6)
        if found == 6:
            st.success(tr("🏅 Detektif Risiko! Semua titik bahaya teridentifikasi.", "🏅 Risk Detective! All hazards identified."))
        st.markdown("#### 🚨 Tantangan manajemen situasi")
        scenario = st.selectbox(tr("Situasi darurat", "Emergency scenario"), [
            tr("Asap terlihat di koridor", "Smoke is visible in the corridor"),
            tr("Air banjir mulai masuk ke lantai dasar", "Floodwater is entering the ground floor")])
        action = st.radio(tr("Pilih tindakan tim", "Choose the team's action"), [
            tr("Aktifkan prosedur sekolah, beri peringatan, evakuasi melalui jalur aman dan lapor petugas",
               "Activate school procedures, alert people, evacuate by a safe route and notify responders"),
            tr("Gunakan lift dan kembali mengambil barang", "Use the elevator and return for belongings"),
            tr("Menyentuh kabel/peralatan yang terendam", "Touch submerged electrical equipment")], key="smp_action")
        if st.button(tr("Jalankan simulasi", "Run simulation"), key="smp_run"):
            if action.startswith("Aktifkan") or action.startswith("Activate"):
                st.success(tr("Keputusan aman. Koordinasikan dengan guru/petugas dan ikuti SOP setempat.",
                              "Safe decision. Coordinate with staff and follow local procedures."))
            else:
                st.error(tr("Keputusan berisiko. Evaluasi ulang tindakan dan ikuti SOP sekolah.", "Risky decision. Reconsider and follow school procedures."))
        st.markdown("#### 🩹 Pos P3K")
        injury = st.selectbox(tr("Teman mengalami kondisi", "A student has"), [
            tr("Luka kecil", "Minor cut"), tr("Terkilir", "Sprain"), tr("Tidak sadar / cedera berat", "Unconscious / serious injury")])
        aid = st.radio(tr("Langkah awal", "First response"), [
            tr("Pastikan lokasi aman, panggil petugas terlatih, jangan memindahkan korban cedera berat sembarangan",
               "Ensure the area is safe, call trained responders, do not move a seriously injured person unnecessarily"),
            tr("Memberi obat sembarangan", "Give random medication"),
            tr("Mengerumuni korban", "Crowd around the person")], key="smp_aid")
        if st.button(tr("Konfirmasi P3K", "Confirm first aid"), key="smp_aid_btn"):
            if aid.startswith("Pastikan") or aid.startswith("Ensure"):
                st.success(tr("Tindakan awal tepat. Penanganan lanjutan harus dilakukan petugas terlatih.",
                              "Good initial response. Further care should be provided by trained responders."))
            else:
                st.warning(tr("Utamakan keamanan lokasi, ruang untuk korban, dan bantuan terlatih.", "Prioritize scene safety, space for the person, and trained help."))

    # SMA: crisis management strategy game
    else:
        st.markdown("### 🧭 Level SMA: Komandan Tim Siaga Bencana")
        st.write(tr("Kamu memimpin tim siaga sekolah. Anggaran dan sumber daya terbatas. Tentukan prioritas mitigasi.",
                    "You lead the school safety team. Budget and resources are limited. Set mitigation priorities."))
        budget = st.slider(tr("Anggaran awal", "Starting budget"), 10, 100, 60, 5, key="sma_budget")
        items = {
            tr("Pelatihan evakuasi", "Evacuation training"): 20,
            tr("Peringatan dini", "Early warning system"): 25,
            tr("Audit keamanan bangunan", "Building safety audit"): 30,
            tr("Aksesibilitas jalur evakuasi", "Accessible evacuation routes"): 20,
            tr("Komunikasi krisis & anti-hoaks", "Crisis communication & anti-hoax"): 15
        }
        selected_items = st.multiselect(tr("Alokasikan program", "Allocate programs"), list(items.keys()), key="sma_programs")
        spend = sum(items[x] for x in selected_items)
        st.metric(tr("Sisa anggaran", "Remaining budget"), f"{budget-spend} / {budget} poin")
        if spend > budget:
            st.error(tr("Anggaran terlampaui. Kurangi program atau tingkatkan alokasi.", "Budget exceeded. Reduce programs or increase allocation."))
        else:
            st.success(tr("Rencana anggaran masih sesuai.", "The budget plan is within limits."))
        st.markdown("#### 🚨 Fase tanggap darurat")
        crisis = st.selectbox(tr("Skenario krisis", "Crisis scenario"), [
            tr("Gempa kuat, beberapa ruang tidak dapat digunakan", "Strong earthquake; some rooms unusable"),
            tr("Banjir mengisolasi akses utama", "Flooding isolates the main access"),
            tr("Informasi palsu menyebar di grup sekolah", "False information spreads in school groups")])
        response = st.selectbox(tr("Keputusan komandan", "Commander's decision"), [
            tr("Aktifkan komando sekolah, verifikasi informasi, bagi peran, prioritaskan kelompok rentan dan koordinasi BPBD/layanan darurat",
               "Activate school command, verify information, assign roles, prioritize vulnerable groups, coordinate with responders"),
            tr("Sebarkan kabar yang belum terverifikasi", "Share unverified claims"),
            tr("Biarkan setiap kelas bertindak sendiri", "Let each class act independently")])
        if st.button(tr("Evaluasi keputusan komandan", "Evaluate command decision"), key="sma_decision"):
            resilience = max(0, min(100, 30 + len(selected_items)*12 - max(0,spend-budget)*2))
            if response.startswith("Aktifkan") or response.startswith("Activate"):
                resilience = min(100, resilience+20)
                st.success(tr("Koordinasi tepat. School Resilience Score simulasi:", "Good coordination. Simulated School Resilience Score:"))
            else:
                resilience = max(5, resilience-20)
                st.warning(tr("Keputusan meningkatkan risiko. School Resilience Score simulasi:", "This decision increases risk. Simulated School Resilience Score:"))
            st.metric("School Resilience Score", f"{resilience}/100")
        st.info(tr("Nilai ini hanya skor permainan, bukan penilaian resmi keselamatan bangunan atau sekolah.",
                   "This is a game score, not an official assessment of school or building safety."))

    with st.expander(tr("🏅 Penghargaan dan sertifikat", "🏅 Awards and certificate")):
        player = st.text_input(tr("Nama pemain untuk sertifikat simulasi", "Player name for simulation certificate"))
        if st.button(tr("Buat sertifikat latihan", "Create practice certificate")):
            if player.strip():
                st.success(tr(f"🏅 {player} — Pahlawan Siaga SPAB. Selesaikan misi dan terus berlatih!",
                              f"🏅 {player} — SPAB Safety Hero. Complete the missions and keep practicing!"))
            else:
                st.warning(tr("Masukkan nama pemain terlebih dahulu.", "Enter a player name first."))

with tabs[5]:
    st.subheader(tr("Panduan dashboard","Dashboard guide"))
    with st.expander(tr("Cara menggunakan filter","How to use filters"), expanded=True):
        st.write(tr("Gunakan sidebar untuk memilih provinsi, kawasan, mengunggah CSV, mengganti bahasa, dan mengubah tema terang/gelap.",
                    "Use the sidebar to select a province or region, upload CSV data, change language, and switch light/dark themes."))
    with st.expander(tr("Tentang peta risiko","About the risk map")):
        st.write(tr("Peta memvisualisasikan indikator yang tersedia di CSV. Titik koordinat adalah perkiraan pusat provinsi. Warna bukan penetapan resmi tingkat bahaya.",
                    "The map visualizes indicators in the CSV. Coordinates are approximate provincial centers. Colors are not official hazard classifications."))
    with st.expander(tr("Format data CSV","CSV data format")):
        st.code("provinsi,wilayah,sekolah_terdata,risiko_utama,risiko_tinggi,jalur_evakuasi_pct,titik_kumpul_pct,rambu_pct,simulasi_pct,skor_kesiapsiagaan")
    st.info(tr("Untuk analisis faktual, gunakan data terverifikasi dari instansi resmi dan cantumkan tahun serta sumber data.",
                "For factual analysis, use verified official data and cite the data year and source."))

st.markdown("---")
st.caption(tr("Dashboard SPAB Indonesia • Edukasi dan monitoring kesiapsiagaan sekolah.",
              "SPAB Indonesia Dashboard • School preparedness education and monitoring."))
