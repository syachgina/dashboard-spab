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
# Palet konsisten: biru, merah, putih, hitam.
if dark:
    page_bg, panel_bg, text_color = "#101827", "#182338", "#FFFFFF"
    muted, border, grid = "#D2D9E5", "#34435C", "#34435C"
    plot_template = "plotly_dark"
else:
    page_bg, panel_bg, text_color = "#FFFFFF", "#F2F5F9", "#111827"
    muted, border, grid = "#374151", "#D5DCE6", "#E3E8EF"
    plot_template = "plotly_white"

st.markdown(f"""
<style>
:root {{ color-scheme: {"dark" if dark else "light"}; }}
.stApp {{ background: {page_bg} !important; color: {text_color} !important; }}
[data-testid="stHeader"] {{ background: {page_bg} !important; }}
[data-testid="stSidebar"] {{ background: {panel_bg} !important; }}
[data-testid="stSidebar"] *, .stApp p, .stApp span, .stApp label,
.stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
[data-testid="stMarkdownContainer"] {{ color: {text_color} !important; }}
[data-testid="stCaptionContainer"] {{ color: {muted} !important; }}
[data-testid="stMetric"] {{ background: {panel_bg}; border: 1px solid {border}; padding: 16px; border-radius: 14px; }}
[data-testid="stMetricLabel"] p {{ color: {muted} !important; }}
[data-testid="stMetricValue"] {{ color: {text_color} !important; }}
[data-baseweb="select"] > div, [data-baseweb="input"] > div,
[data-testid="stTextInput"] input, [data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea {{ background: {panel_bg} !important; color: {text_color} !important; }}
[data-baseweb="select"] *, [data-baseweb="popover"] *, [role="listbox"] * {{ color: #111827 !important; }}
.stTabs [data-baseweb="tab"] {{ color: {text_color} !important; }}
.hero {{ padding: 26px 28px; border-radius: 18px; margin-bottom: 18px;
  background: linear-gradient(110deg, #123B78, #1769AA 68%, #C62828); color: #FFFFFF !important; }}
.hero h1, .hero p {{ color: #FFFFFF !important; }}
.section-card {{ background: {panel_bg}; border: 1px solid {border}; border-radius: 14px; padding: 14px 18px; margin-bottom: 10px; }}
.spab-mascot {{ display:inline-block; font-size: 2rem; animation: bob 2.4s ease-in-out infinite; }}
@keyframes bob {{ 0%,100% {{ transform: translateY(0) rotate(-5deg); }} 50% {{ transform: translateY(-9px) rotate(5deg); }} }}
@keyframes sparkle {{ 0%,100% {{ opacity:.45; transform:scale(.9); }} 50% {{ opacity:1; transform:scale(1.12); }} }}
.sparkle {{ display:inline-block; animation:sparkle 1.8s ease-in-out infinite; }}
.stButton > button[kind="primary"] {{ background: #C62828 !important; border-color:#C62828 !important; color:#FFFFFF !important; }}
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
                     color="skor_kesiapsiagaan", color_continuous_scale=[[0, "#C62828"], [0.5, "#1769AA"], [1, "#111827"]],
                     range_x=[0, 100], labels={"skor_kesiapsiagaan": "Skor", "provinsi": "Provinsi"})
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(chart_layout(fig, max(420, 28 * len(ranked))), use_container_width=True)

    with right:
        st.markdown("#### Komposisi data sekolah per kawasan")
        area = view.groupby("wilayah", as_index=False)["sekolah_terdata"].sum()
        fig = px.pie(area, names="wilayah", values="sekolah_terdata", hole=0.55,
                     color_discrete_sequence=["#1769AA", "#C62828", "#111827", "#6B7280", "#4B83C3", "#E05A5A"])
        fig.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(chart_layout(fig, 420), use_container_width=True)

    st.markdown("#### Perbandingan komponen kesiapsiagaan")
    component_cols = ["jalur_evakuasi_pct", "titik_kumpul_pct", "rambu_pct", "simulasi_pct"]
    labels = ["Jalur evakuasi", "Titik kumpul", "Rambu", "Simulasi"]
    comp = pd.DataFrame({"Komponen": labels, "Cakupan (%)": [safe_mean(c) for c in component_cols]})
    fig = px.bar(comp, x="Komponen", y="Cakupan (%)", text_auto=".1f",
                 color="Cakupan (%)", color_continuous_scale=[[0, "#C62828"], [0.5, "#1769AA"], [1, "#111827"]], range_y=[0, 100])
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
                     color_discrete_sequence=["#1769AA", "#C62828", "#111827", "#6B7280", "#4B83C3", "#E05A5A"])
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
    fig = px.imshow(heat, aspect="auto", color_continuous_scale=[[0, "#FFFFFF"], [0.5, "#4B83C3"], [1, "#C62828"]],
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
    st.subheader("🎮 Zona Game SPAB — 7 permainan interaktif")
    st.markdown('<div class="section-card"><span class="spab-mascot">🏫</span> <b>Selamat datang, Agen Siaga!</b> <span class="sparkle">✨</span><br>Belajar kesiapsiagaan lewat tantangan singkat. Kumpulkan poin dan jadilah Sahabat Sekolah Aman Bencana!</div>', unsafe_allow_html=True)
    game_tabs = st.tabs(["1. Kuis Cepat", "2. Benar/Salah", "3. Pilih Aksi", "4. Tas Siaga", "5. Pasangkan", "6. Urutan Aman", "7. Detektif Risiko"])

    def award_once(key, points):
        if key not in st.session_state:
            st.session_state[key] = True
            st.session_state.spab_game_points = st.session_state.get("spab_game_points", 0) + points
            return True
        return False

    st.session_state.setdefault("spab_game_points", 0)
    st.metric("🏅 Total poin permainan", st.session_state.spab_game_points)

    # Game 1: pilihan ganda
    with game_tabs[0]:
        st.markdown("#### ⚡ Kuis Cepat")
        q1 = "Saat gempa terjadi ketika kamu berada di dalam kelas, tindakan awal paling aman adalah ..."
        a1 = ["Berlindung di bawah meja kokoh dan lindungi kepala", "Berlari ke lift", "Berdiri dekat jendela"]
        ans = st.radio(q1, a1, key="g1_answer")
        if st.button("Periksa Kuis", key="g1_check"):
            if ans == a1[0]:
                if award_once("g1_done", 10): st.success("Tepat! +10 poin 🎉")
                else: st.info("Jawaban benar. Poin game ini sudah dihitung.")
            else: st.error("Belum tepat. Ingat: lindungi diri saat guncangan!")

    # Game 2: benar/salah
    with game_tabs[1]:
        st.markdown("#### ✅ Benar atau Salah")
        st.write("Ketika terjadi kebakaran, kita boleh menggunakan lift agar lebih cepat turun.")
        tf = st.radio("Pernyataan tersebut ...", ["Benar", "Salah"], key="g2_answer", horizontal=True)
        if st.button("Kunci Jawaban", key="g2_check"):
            if tf == "Salah":
                if award_once("g2_done", 10): st.success("Betul! Jangan gunakan lift saat kebakaran. +10 poin")
                else: st.info("Betul, poin sudah dihitung.")
            else: st.error("Kurang tepat. Gunakan tangga/jalur evakuasi yang aman.")

    # Game 3: pilih aksi dalam skenario
    with game_tabs[2]:
        st.markdown("#### 🚦 Pilih Aksi Teraman")
        st.write("Kamu berada di sekolah pesisir dan merasakan gempa kuat serta lama.")
        action = st.radio("Apa tindakanmu?", ["Segera menuju tempat tinggi melalui jalur evakuasi", "Mendekati pantai untuk melihat kondisi laut", "Menunggu teman mengunggah informasi"], key="g3_answer")
        if st.button("Jalankan Pilihan", key="g3_check"):
            if action.startswith("Segera"):
                if award_once("g3_done", 15): st.success("Keputusan tepat! +15 poin 🌊")
                else: st.info("Keputusan tepat, poin sudah dihitung.")
            else: st.error("Gempa kuat/lama di pesisir dapat menjadi tanda bahaya tsunami. Segera evakuasi.")

    # Game 4: checklist tas siaga
    with game_tabs[3]:
        st.markdown("#### 🎒 Susun Tas Siaga")
        st.write("Pilih perlengkapan yang sebaiknya tersedia dalam tas siaga pribadi.")
        essentials = ["Air minum", "Obat pribadi", "Senter", "Peluit", "Dokumen penting dalam pelindung", "Mainan besar yang berat"]
        chosen = st.multiselect("Pilih perlengkapan", essentials, key="g4_items")
        if st.button("Cek Tas Siaga", key="g4_check"):
            correct_items = set(essentials[:-1])
            if set(chosen) == correct_items:
                if award_once("g4_done", 15): st.success("Tas siagamu lengkap! +15 poin 🎒")
                else: st.info("Benar, poin sudah dihitung.")
            else:
                st.warning("Periksa lagi. Prioritaskan kebutuhan dasar, penerangan, komunikasi, dan obat pribadi.")

    # Game 5: pasangkan jenis bencana dan respons
    with game_tabs[4]:
        st.markdown("#### 🧩 Pasangkan Bencana dengan Respons")
        pairs = {"Gempa bumi": "Merunduk, berlindung, dan berpegangan", "Banjir": "Evakuasi ke tempat lebih tinggi", "Kebakaran": "Keluar melalui jalur aman, jangan gunakan lift"}
        p1 = st.selectbox("Gempa bumi", ["Pilih respons"] + list(pairs.values()), key="g5a")
        p2 = st.selectbox("Banjir", ["Pilih respons"] + list(pairs.values()), key="g5b")
        p3 = st.selectbox("Kebakaran", ["Pilih respons"] + list(pairs.values()), key="g5c")
        if st.button("Cocokkan", key="g5_check"):
            if [p1,p2,p3] == list(pairs.values()):
                if award_once("g5_done", 15): st.success("Semua pasangan cocok! +15 poin 🧩")
                else: st.info("Semua benar, poin sudah dihitung.")
            else: st.error("Masih ada pasangan yang tertukar. Coba lagi!")

    # Game 6: urutan evakuasi
    with game_tabs[5]:
        st.markdown("#### 🔢 Urutkan Langkah Evakuasi")
        st.write("Pilih urutan yang paling tepat setelah alarm evakuasi berbunyi.")
        order = st.radio("Urutan tindakan", [
            "Tetap tenang → ikuti jalur aman → menuju titik kumpul → pendataan",
            "Ambil semua barang → kembali ke kelas → baru keluar",
            "Berdesakan di pintu → berpencar → pulang sendiri"
        ], key="g6_answer")
        if st.button("Periksa Urutan", key="g6_check"):
            if order.startswith("Tetap tenang"):
                if award_once("g6_done", 15): st.success("Urutan aman! +15 poin 🚶")
                else: st.info("Benar, poin sudah dihitung.")
            else: st.error("Utamakan ketenangan, jalur evakuasi, titik kumpul, dan pendataan.")

    # Game 7: detektif risiko
    with game_tabs[6]:
        st.markdown("#### 🔎 Detektif Risiko Sekolah")
        st.write("Kamu melihat kabel listrik terkelupas di dekat area yang sering basah. Apa tindakan paling tepat?")
        detective = st.radio("Pilih tindakan", ["Jangan sentuh, amankan area dari jarak aman, lalu laporkan kepada petugas", "Menyiramnya dengan air", "Memegang kabel untuk memeriksa"] , key="g7_answer")
        if st.button("Selesaikan Investigasi", key="g7_check"):
            if detective.startswith("Jangan sentuh"):
                if award_once("g7_done", 20): st.success("Kasus terselesaikan! Bahaya listrik dikenali. +20 poin 🕵️")
                else: st.info("Tepat, poin sudah dihitung.")
            else: st.error("Jangan mendekati atau menyentuh kabel rusak, terutama di area basah. Laporkan kepada petugas.")

    earned = sum(1 for k in ["g1_done","g2_done","g3_done","g4_done","g5_done","g6_done","g7_done"] if st.session_state.get(k))
    st.progress(earned / 7, text=f"Progres permainan: {earned}/7 game diselesaikan")
    if earned == 7:
        st.balloons()
        st.success("🏆 Luar biasa! Kamu menuntaskan seluruh 7 game. Terus sebarkan budaya siaga bencana!")
    with st.expander("Catatan keselamatan"):
        st.write("Permainan ini untuk edukasi dasar, bukan pengganti SOP sekolah, pelatihan resmi, simulasi lapangan, atau arahan petugas. Sesuaikan tindakan dengan kondisi setempat dan informasi resmi.")

# --------------------------- PANDUAN ---------------------------
with tabs[4]:
    st.subheader("Panduan penggunaan")
    st.markdown("""
    - Gunakan pilihan **Mode tampilan** di sidebar untuk mengganti mode terang/gelap. Warna teks otomatis dibuat kontras: gelap pada latar terang dan putih pada latar gelap.
    - Pilih provinsi dan kawasan untuk memfilter seluruh ringkasan.
    - Ringkasan berisi indikator, grafik komposisi, perbandingan komponen, serta daftar skor.
    - Analisis Risiko berisi diagram distribusi, scatter plot, heatmap, dan profil radar provinsi.
    - Data Provinsi dapat dilihat dan diunduh dalam format CSV.
    - Game Simulasi menyediakan tujuh permainan: kuis cepat, benar/salah, pilih aksi, tas siaga, pasangkan respons, urutan evakuasi, dan detektif risiko.
    - Unggah CSV dengan struktur kolom yang sesuai untuk mengganti data demo.

    **Catatan data:** dataset bawaan mencakup daftar provinsi untuk demonstrasi. Nilai jumlah sekolah, risiko, cakupan fasilitas, dan skor bersifat sintetis/ilustratif, bukan statistik resmi. Jangan gunakan untuk pemeringkatan atau keputusan kebijakan.
    """)
    st.code(", ".join(REQUIRED), language="text")

st.caption("Dashboard SPAB Indonesia • Template edukasi dan monitoring dengan data demo.")
