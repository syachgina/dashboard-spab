import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="Dashboard SPAB Indonesia",
    page_icon="🏫",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------- TEMA ---------------------------
with st.sidebar:
    st.title("⚙️ Pengaturan Dashboard")
    mode = st.radio("Mode tampilan", ["Terang", "Gelap"], horizontal=True, index=0)
    st.caption("Pilih mode sesuai kenyamanan membaca.")

dark = mode == "Gelap"
if dark:
    page_bg, panel_bg, text_color = "#101820", "#1B2836", "#F3F6FA"
    muted, border, grid = "#B8C4D1", "#344456", "#344456"
    plot_template = "plotly_dark"
else:
    page_bg, panel_bg, text_color = "#F4F7FA", "#FFFFFF", "#172B4D"
    muted, border, grid = "#526581", "#DCE4EE", "#E7EDF4"
    plot_template = "plotly_white"

st.markdown(f"""
<style>
:root {{
  color-scheme: {"dark" if dark else "light"};
}}
.stApp {{ background: {page_bg}; color: {text_color}; }}
[data-testid="stHeader"] {{ background: {page_bg}; }}
[data-testid="stSidebar"] {{ background: {panel_bg}; }}
[data-testid="stSidebar"] * {{ color: {text_color} !important; }}
.stApp, .stApp p, .stApp span, .stApp label, .stApp li,
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp [data-testid="stMarkdownContainer"] {{ color: {text_color}; }}
.stCaption, [data-testid="stCaptionContainer"] {{ color: {muted} !important; }}
[data-testid="stMetric"] {{
  background: {panel_bg}; border: 1px solid {border};
  padding: 16px; border-radius: 14px;
}}
[data-testid="stMetricLabel"] p {{ color: {muted} !important; }}
[data-testid="stMetricValue"] {{ color: {text_color} !important; }}
[data-baseweb="select"] > div, [data-baseweb="input"] > div,
[data-testid="stTextInput"] input, [data-testid="stNumberInput"] input {{
  background: {panel_bg}; color: {text_color};
}}
.stTabs [data-baseweb="tab-list"] {{ gap: 8px; }}
.stTabs [data-baseweb="tab"] {{ color: {text_color}; }}
.hero {{
  padding: 26px 28px; border-radius: 18px; margin-bottom: 18px;
  background: linear-gradient(110deg, #063B32, #087F5B);
  color: #FFFFFF !important;
}}
.hero h1, .hero p {{ color: #FFFFFF !important; }}
.section-card {{
  background: {panel_bg}; border: 1px solid {border};
  border-radius: 14px; padding: 14px 18px; margin-bottom: 10px;
}}
hr {{ border-color: {border}; }}
</style>
""", unsafe_allow_html=True)

# --------------------------- DATA ---------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_CANDIDATES = [
    BASE_DIR / "spab_demo_indonesia.csv",
    BASE_DIR / "data" / "spab_demo_indonesia.csv"
]

@st.cache_data
def load_demo():
    for path in DATA_CANDIDATES:
        if path.exists():
            return pd.read_csv(path)
    raise FileNotFoundError(
        "Dataset tidak ditemukan. Letakkan spab_demo_indonesia.csv "
        "sejajar dengan app.py di repository GitHub."
    )

REQUIRED = [
    "provinsi", "wilayah", "sekolah_terdata", "risiko_utama",
    "risiko_tinggi", "jalur_evakuasi_pct", "titik_kumpul_pct",
    "rambu_pct", "simulasi_pct", "skor_kesiapsiagaan"
]

try:
    uploaded = st.sidebar.file_uploader("Unggah data SPAB (CSV)", type=["csv"])
    df = pd.read_csv(uploaded) if uploaded is not None else load_demo()
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        st.error("Kolom CSV belum lengkap: " + ", ".join(missing))
        st.stop()
except Exception as exc:
    st.error("Data SPAB gagal dimuat.")
    st.exception(exc)
    st.info("Pastikan file CSV berada di folder utama repository dan namanya tepat: spab_demo_indonesia.csv")
    st.stop()

for col in ["sekolah_terdata", "risiko_tinggi", "jalur_evakuasi_pct",
            "titik_kumpul_pct", "rambu_pct", "simulasi_pct",
            "skor_kesiapsiagaan"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["provinsi"]).copy()
if uploaded is None:
    st.sidebar.info("Data bawaan adalah data demo sintetis, bukan statistik resmi.")

# --------------------------- FILTER ---------------------------
prov_options = ["Seluruh Indonesia"] + sorted(df["provinsi"].astype(str).unique().tolist())
prov = st.sidebar.selectbox("Pilih provinsi", prov_options)
region_options = ["Semua kawasan"] + sorted(df["wilayah"].dropna().astype(str).unique().tolist())
region = st.sidebar.selectbox("Pilih kawasan", region_options)

view = df.copy()
if prov != "Seluruh Indonesia":
    view = view[view["provinsi"].astype(str) == prov]
if region != "Semua kawasan":
    view = view[view["wilayah"].astype(str) == region]
if view.empty:
    st.warning("Tidak ada data untuk filter yang dipilih.")
    st.stop()

# --------------------------- HELPERS ---------------------------
def chart_layout(fig, height=400):
    fig.update_layout(
        template=plot_template, height=height,
        paper_bgcolor=panel_bg, plot_bgcolor=panel_bg,
        font=dict(color=text_color),
        margin=dict(l=20, r=20, t=55, b=25),
        legend=dict(font=dict(color=text_color)),
    )
    fig.update_xaxes(gridcolor=grid, zerolinecolor=grid)
    fig.update_yaxes(gridcolor=grid, zerolinecolor=grid)
    return fig

def safe_mean(col):
    return float(view[col].mean()) if view[col].notna().any() else 0.0

# --------------------------- HEADER ---------------------------
st.markdown("""
<div class="hero">
  <h1>🏫 Dashboard SPAB Indonesia</h1>
  <p>Monitoring risiko bencana, keamanan fasilitas, dan kesiapsiagaan satuan pendidikan.</p>
</div>
""", unsafe_allow_html=True)

tabs = st.tabs(["📊 Ringkasan", "⚠️ Analisis Risiko", "🗺️ Data Provinsi",
                "🎮 Game Simulasi", "📘 Panduan"])

# --------------------------- RINGKASAN ---------------------------
with tabs[0]:
    st.subheader("Ringkasan indikator")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Sekolah terdata (demo)", f"{int(view['sekolah_terdata'].fillna(0).sum()):,}")
    c2.metric("Provinsi ditampilkan", f"{view['provinsi'].nunique()} / 38")
    c3.metric("Skor kesiapsiagaan", f"{safe_mean('skor_kesiapsiagaan'):.1f}/100")
    c4.metric("Cakupan simulasi", f"{safe_mean('simulasi_pct'):.1f}%")
    st.caption("Angka bawaan merupakan data sintetis untuk demonstrasi, bukan statistik resmi.")

    left, right = st.columns(2)
    with left:
        st.markdown("#### Skor kesiapsiagaan per provinsi")
        ranked = view.sort_values("skor_kesiapsiagaan", ascending=True)
        fig = px.bar(ranked, x="skor_kesiapsiagaan", y="provinsi", orientation="h",
                     color="skor_kesiapsiagaan", color_continuous_scale="Teal",
                     range_x=[0, 100], labels={"skor_kesiapsiagaan": "Skor", "provinsi": "Provinsi"})
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(chart_layout(fig, max(420, 28 * len(ranked))), use_container_width=True)

    with right:
        st.markdown("#### Komposisi data sekolah per kawasan")
        area = view.groupby("wilayah", as_index=False)["sekolah_terdata"].sum()
        fig = px.pie(area, names="wilayah", values="sekolah_terdata", hole=0.55,
                     color_discrete_sequence=px.colors.qualitative.Safe)
        fig.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(chart_layout(fig, 420), use_container_width=True)

    st.markdown("#### Perbandingan komponen kesiapsiagaan")
    component_cols = ["jalur_evakuasi_pct", "titik_kumpul_pct", "rambu_pct", "simulasi_pct"]
    labels = ["Jalur evakuasi", "Titik kumpul", "Rambu", "Simulasi"]
    comp = pd.DataFrame({"Komponen": labels, "Cakupan (%)": [safe_mean(c) for c in component_cols]})
    fig = px.bar(comp, x="Komponen", y="Cakupan (%)", text_auto=".1f",
                 color="Cakupan (%)", color_continuous_scale="Teal", range_y=[0, 100])
    fig.update_layout(coloraxis_showscale=False)
    st.plotly_chart(chart_layout(fig, 360), use_container_width=True)

    low, high = st.columns(2)
    with low:
        st.markdown("#### 5 provinsi dengan skor terendah")
        bottom = view.nsmallest(5, "skor_kesiapsiagaan")[["provinsi", "skor_kesiapsiagaan"]]
        st.dataframe(bottom, hide_index=True, use_container_width=True)
    with high:
        st.markdown("#### 5 provinsi dengan skor tertinggi")
        top = view.nlargest(5, "skor_kesiapsiagaan")[["provinsi", "skor_kesiapsiagaan"]]
        st.dataframe(top, hide_index=True, use_container_width=True)

# --------------------------- ANALISIS RISIKO ---------------------------
with tabs[1]:
    st.subheader("Eksplorasi risiko bencana")
    l, r = st.columns(2)
    risk_counts = view["risiko_utama"].fillna("Belum diisi").value_counts().rename_axis("Jenis risiko").reset_index(name="Jumlah provinsi")
    with l:
        st.markdown("#### Distribusi jenis risiko utama")
        fig = px.pie(risk_counts, names="Jenis risiko", values="Jumlah provinsi", hole=0.48,
                     color_discrete_sequence=px.colors.qualitative.Safe)
        st.plotly_chart(chart_layout(fig, 390), use_container_width=True)
    with r:
        st.markdown("#### Hubungan indikator risiko dan kesiapsiagaan")
        fig = px.scatter(view, x="risiko_tinggi", y="skor_kesiapsiagaan",
                         size="sekolah_terdata", color="risiko_utama",
                         hover_name="provinsi",
                         labels={"risiko_tinggi": "Indikator risiko tinggi (demo)",
                                 "skor_kesiapsiagaan": "Skor kesiapsiagaan"})
        st.plotly_chart(chart_layout(fig, 390), use_container_width=True)

    st.markdown("#### Peta panas komponen kesiapsiagaan")
    heat = view.set_index("provinsi")[component_cols].rename(columns=dict(zip(
        component_cols, ["Jalur evakuasi", "Titik kumpul", "Rambu", "Simulasi"])))
    fig = px.imshow(heat, aspect="auto", color_continuous_scale="YlGn",
                    labels=dict(x="Komponen", y="Provinsi", color="Cakupan (%)"))
    st.plotly_chart(chart_layout(fig, max(360, 28 * len(heat))), use_container_width=True)

    if prov != "Seluruh Indonesia":
        st.markdown("#### Profil kesiapsiagaan provinsi terpilih")
        row = view.iloc[0]
        radar_labels = ["Jalur evakuasi", "Titik kumpul", "Rambu", "Simulasi"]
        radar_values = [row[c] for c in component_cols]
        radar = go.Figure()
        radar.add_trace(go.Scatterpolar(r=radar_values + radar_values[:1],
                                        theta=radar_labels + radar_labels[:1],
                                        fill="toself", name=str(row["provinsi"])))
        radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
                            showlegend=False)
        st.plotly_chart(chart_layout(radar, 390), use_container_width=True)

    st.warning("Gunakan kajian risiko dan data terverifikasi untuk keputusan nyata. Visualisasi data demo hanya untuk pembelajaran.")

# --------------------------- DATA PROVINSI ---------------------------
with tabs[2]:
    st.subheader("Direktori provinsi")
    st.write(f"Menampilkan **{len(view)}** baris data sesuai filter.")
    st.dataframe(view, use_container_width=True, hide_index=True)
    st.download_button("⬇️ Unduh data yang ditampilkan",
                       view.to_csv(index=False).encode("utf-8"),
                       "spab_indonesia.csv", "text/csv")
    st.markdown("#### Ringkasan per kawasan")
    area_summary = view.groupby("wilayah", as_index=False).agg(
        Jumlah_Provinsi=("provinsi", "nunique"),
        Sekolah_Demo=("sekolah_terdata", "sum"),
        Rata_rata_Skor=("skor_kesiapsiagaan", "mean")
    )
    st.dataframe(area_summary, use_container_width=True, hide_index=True)

# --------------------------- GAME ---------------------------
with tabs[3]:
    st.subheader("🎮 Misi Siaga Sekolah")
    st.write("Jawab lima skenario. Setiap jawaban tepat memperoleh 10 poin.")
    missions = [
        ("Gempa bumi", "Kamu sedang belajar ketika kelas mulai berguncang.",
         ["Berlari ke tangga saat guncangan", "Merunduk, berlindung di bawah meja kokoh, dan berpegangan", "Berdiri dekat jendela"], 1,
         "Lindungi kepala dan tubuh, jauhi kaca, dan tunggu guncangan berhenti sebelum evakuasi sesuai arahan."),
        ("Banjir", "Air mulai menggenangi halaman sekolah. Apa prioritasnya?",
         ["Menuju tempat lebih tinggi melalui rute aman", "Menerobos arus banjir", "Pergi ke ruang bawah tanah"], 0,
         "Ikuti rencana evakuasi menuju tempat lebih tinggi. Jangan menerobos arus banjir."),
        ("Kebakaran", "Alarm berbunyi dan asap terlihat di koridor.",
         ["Gunakan lift", "Evakuasi tertib melalui jalur aman menuju titik kumpul", "Kembali mengambil tas"], 1,
         "Jangan gunakan lift atau kembali mengambil barang. Lakukan pendataan di titik kumpul."),
        ("Tsunami", "Sekolah pesisir merasakan gempa kuat dan lama.",
         ["Segera evakuasi ke tempat tinggi/menjauh dari pantai sesuai rute", "Pergi ke pantai melihat laut", "Menunggu video viral"], 0,
         "Gempa kuat atau lama di pesisir adalah peringatan alami. Segera menuju tempat tinggi dan ikuti informasi resmi."),
        ("Longsor", "Retakan tanah muncul di lereng dekat sekolah setelah hujan.",
         ["Mendekati retakan untuk merekam", "Menjauh, melapor, dan ikuti arahan evakuasi", "Tetap beraktivitas"], 1,
         "Jauhi lereng yang menunjukkan tanda pergerakan tanah dan laporkan kepada petugas.")
    ]
    if "mission" not in st.session_state:
        st.session_state.mission = 0
        st.session_state.score = 0
        st.session_state.answered = {}

    n = st.session_state.mission
    if n >= len(missions):
        st.success(f"Misi selesai! Skor akhir: {st.session_state.score}/50")
        if st.session_state.score >= 40:
            st.balloons()
            st.write("Hebat! Pengetahuan kesiapsiagaanmu sangat baik.")
        elif st.session_state.score >= 20:
            st.write("Bagus! Pelajari kembali penjelasan untuk meningkatkan kesiapsiagaan.")
        else:
            st.write("Terus berlatih dan pelajari prosedur keselamatan sekolah.")
        if st.button("🔄 Main lagi"):
            st.session_state.mission = 0
            st.session_state.score = 0
            st.session_state.answered = {}
            st.rerun()
    else:
        hazard, question, options, correct, explanation = missions[n]
        st.progress(n / len(missions), text=f"Misi {n+1} dari {len(missions)}")
        st.info(f"**{hazard}:** {question}")
        choice = st.radio("Pilih tindakan paling aman:", options, key=f"mission_choice_{n}")
        if n not in st.session_state.answered:
            if st.button("Periksa jawaban", type="primary"):
                ok = options.index(choice) == correct
                st.session_state.answered[n] = (ok, explanation)
                if ok:
                    st.session_state.score += 10
                st.rerun()
        else:
            ok, explanation = st.session_state.answered[n]
            st.success("Benar! +10 poin." if ok else "Belum tepat. Pelajari penjelasannya.")
            st.write(explanation)
            if st.button("Misi berikutnya"):
                st.session_state.mission += 1
                st.rerun()
        st.metric("Skor sementara", f"{st.session_state.score} poin")
    with st.expander("Catatan keselamatan"):
        st.write("Game ini latihan pengetahuan dasar, bukan pengganti SOP sekolah, latihan evakuasi, pelatihan resmi, atau arahan petugas. Ikuti prosedur sesuai kondisi setempat.")

# --------------------------- PANDUAN ---------------------------
with tabs[4]:
    st.subheader("Panduan penggunaan")
    st.markdown("""
    - Gunakan pilihan **Mode tampilan** di sidebar untuk mengganti mode terang/gelap.
    - Pilih provinsi dan kawasan untuk memfilter seluruh ringkasan.
    - Ringkasan berisi indikator, grafik komposisi, perbandingan komponen, serta daftar skor.
    - Analisis Risiko berisi diagram distribusi, scatter plot, heatmap, dan profil radar provinsi.
    - Data Provinsi dapat dilihat dan diunduh dalam format CSV.
    - Game Simulasi menguji pengetahuan respons terhadap bencana.
    - Unggah CSV dengan struktur kolom yang sesuai untuk mengganti data demo.

    **Catatan data:** dataset bawaan mencakup daftar provinsi untuk demonstrasi. Nilai jumlah sekolah, risiko, cakupan fasilitas, dan skor bersifat sintetis/ilustratif, bukan statistik resmi. Jangan gunakan untuk pemeringkatan atau keputusan kebijakan.
    """)
    st.code(", ".join(REQUIRED), language="text")

st.caption("Dashboard SPAB Indonesia • Template edukasi dan monitoring dengan data demo.")
