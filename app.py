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
    BG, PANEL, TEXT, MUTED, BORDER = "#171717", "#242424", "#FFFFFF", "#E5E5E5", "#454545"
    RED, RED2, WHITE, BLACK = "#EF4444", "#991B1B", "#FFFFFF", "#111111"
    PLOT = "plotly_dark"
else:
    BG, PANEL, TEXT, MUTED, BORDER = "#FFF8F8", "#FFFFFF", "#202020", "#555555", "#F0CACA"
    RED, RED2, WHITE, BLACK = "#C62828", "#8E1717", "#FFFFFF", "#171717"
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
    tr("🎮 7 Game Siaga", "🎮 7 Safety Games"),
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

# ---------- 7 EDUCATIONAL MINI GAMES ----------
games = [
    {"name":("Kuis Cepat","Quick Quiz"),"q":("Saat gempa terjadi di kelas, tindakan awal yang tepat adalah…","During an earthquake in class, the best first action is…"),
     "opts":(["Merunduk, berlindung, dan berpegangan","Berlari ke jendela","Menggunakan lift"],["Drop, cover, and hold on","Run to the window","Use the elevator"]), "ans":0,
     "why":("Lindungi kepala dan tubuh, jauhi kaca, lalu evakuasi setelah guncangan berhenti sesuai arahan.","Protect your head and body, stay away from glass, then evacuate after shaking stops as directed.")},
    {"name":("Benar atau Salah","True or False"),"q":("Saat banjir, aman menerobos arus air yang terlihat dangkal.","During a flood, it is safe to walk through moving water that looks shallow."),
     "opts":(["Benar","Salah"],["True","False"]), "ans":1,
     "why":("Arus dangkal pun dapat menjatuhkan dan menyeret seseorang.","Even shallow moving water can knock a person down and sweep them away.")},
    {"name":("Pilih Aksi Teraman","Choose the Safest Action"),"q":("Tercium bau gas/asap di area sekolah. Apa tindakanmu?","You smell gas or smoke at school. What do you do?"),
     "opts":(["Mencari sumber sendiri","Menjauh, beri tahu guru/petugas, ikuti prosedur","Menyalakan sakelar"],["Investigate alone","Move away, alert staff, follow procedures","Turn on a switch"]), "ans":1,
     "why":("Jangan mendekati sumber bahaya atau mengoperasikan sakelar di area yang dicurigai ada gas.","Do not approach the source or operate switches where gas may be present.")},
    {"name":("Susun Tas Siaga","Emergency Bag"),"q":("Pilih barang yang paling tepat untuk tas siaga.","Choose the most suitable emergency-bag items."),
     "opts":(["Air minum, P3K, senter, peluit","Kaca, lilin menyala, barang pecah belah","Mainan besar saja"],["Drinking water, first aid kit, flashlight, whistle","Glass, lit candle, breakables","Only large toys"]), "ans":0,
     "why":("Pilih kebutuhan dasar yang aman dan sesuai kebutuhan pribadi/sekolah.","Choose safe essentials suited to personal and school needs.")},
    {"name":("Pasangkan Bencana","Match the Hazard"),"q":("Gempa kuat di wilayah pesisir: respons paling tepat?","Strong earthquake in a coastal area: best response?"),
     "opts":(["Menuju pantai","Segera menuju tempat tinggi/menjauh dari pantai","Menunggu di tepi laut"],["Go to the beach","Move to high ground/away from the coast immediately","Wait by the shore"]), "ans":1,
     "why":("Gempa kuat atau lama di pesisir dapat menjadi tanda tsunami. Ikuti jalur evakuasi resmi.","A strong or long coastal earthquake can be a tsunami warning. Follow official evacuation routes.")},
    {"name":("Urutan Evakuasi","Evacuation Order"),"q":("Apa urutan yang benar saat alarm evakuasi berbunyi?","What is the correct order when an evacuation alarm sounds?"),
     "opts":(["Panik—berlari—kembali mengambil barang","Tetap tenang—ikuti arahan—gunakan jalur aman—menuju titik kumpul","Berfoto—menunggu teman—gunakan lift"],["Panic—run—return for belongings","Stay calm—follow instructions—use safe route—go to assembly point","Take photos—wait—use elevator"]), "ans":1,
     "why":("Tetap tenang, jangan gunakan lift, dan lakukan pendataan di titik kumpul.","Stay calm, do not use elevators, and check attendance at the assembly point.")},
    {"name":("Detektif Risiko","Risk Detective"),"q":("Kamu melihat kabel listrik terkelupas dekat genangan air. Apa yang harus dilakukan?","You see a damaged electrical cable near pooled water. What should you do?"),
     "opts":(["Menyentuh untuk memeriksa","Menjauhkan orang dan segera melapor kepada petugas","Menyiram dengan air"],["Touch it to inspect","Keep people away and immediately report it","Pour water on it"]), "ans":1,
     "why":("Jangan menyentuh kabel atau air di sekitarnya. Jauhkan orang dan laporkan kepada petugas berwenang.","Do not touch the cable or nearby water. Keep people away and notify authorized staff.")}
]

with tabs[4]:
    st.subheader(tr("🎮 Tujuh permainan edukasi SPAB", "🎮 Seven SPAB learning games"))
    st.caption(tr("Pilih permainan, jawab tantangan, dan kumpulkan poin.", "Choose a game, answer the challenge, and collect points."))
    game_names = [tr(g["name"][0],g["name"][1]) for g in games]
    selected = st.selectbox(tr("Pilih permainan","Choose a game"), game_names)
    idx = game_names.index(selected)
    g = games[idx]
    if "game_scores" not in st.session_state:
        st.session_state.game_scores = {}
    if "game_answers" not in st.session_state:
        st.session_state.game_answers = {}
    st.progress((idx+1)/7, text=tr(f"Permainan {idx+1} dari 7", f"Game {idx+1} of 7"))
    st.markdown(f"### {idx+1}. {selected}")
    st.info(g["q"][0] if ID else g["q"][1])
    options = g["opts"][0] if ID else g["opts"][1]
    choice = st.radio(tr("Pilih jawaban","Choose your answer"), options, key=f"game_choice_{idx}")
    if st.button(tr("Periksa jawaban","Check answer"), key=f"check_game_{idx}", type="primary"):
        correct = options.index(choice) == g["ans"]
        st.session_state.game_answers[idx] = correct
        st.session_state.game_scores[idx] = 10 if correct else 0
    if idx in st.session_state.game_answers:
        if st.session_state.game_answers[idx]:
            st.success(tr("🎉 Tepat! Kamu mendapat 10 poin.","🎉 Correct! You earned 10 points."))
        else:
            st.error(tr("Belum tepat. Pelajari penjelasan berikut.","Not quite. Review the explanation below."))
        st.write(g["why"][0] if ID else g["why"][1])
    total = sum(st.session_state.game_scores.values())
    st.metric(tr("Total poin dari 7 permainan","Total points across 7 games"), f"{total}/70")
    st.progress(total/70)
    if st.button(tr("🔄 Ulangi semua permainan","🔄 Reset all games")):
        st.session_state.game_scores = {}
        st.session_state.game_answers = {}
        st.rerun()
    with st.expander(tr("Catatan keselamatan","Safety note")):
        st.write(tr("Permainan ini untuk edukasi dasar, bukan pengganti SOP sekolah, latihan evakuasi, pelatihan resmi, atau arahan petugas.",
                    "These games provide basic education and do not replace school SOPs, evacuation drills, official training, or instructions from authorities."))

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
