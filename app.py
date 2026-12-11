import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Dashboard SPAB", page_icon="🏫", layout="wide")

# ---------- Theme ----------
st.markdown("""
<style>
.main {background-color:#f5f7fa;}
[data-testid="stMetric"] {background:#ffffff; padding:16px; border:1px solid #e5e7eb; border-radius:12px;}
.block-container {padding-top:1.5rem;}
</style>
""", unsafe_allow_html=True)

st.title("🏫 Dashboard SPAB")
st.caption("Satuan Pendidikan Aman Bencana | Monitoring risiko, keamanan fasilitas, dan kesiapsiagaan sekolah")

DATA_PATH = Path(__file__).parent / "data" / "spab_demo.csv"

@st.cache_data
def load_demo():
    return pd.read_csv(DATA_PATH)

def normalize(df):
    expected = ["sekolah","jenjang","kabupaten_kota","provinsi","risiko_utama",
                "tingkat_risiko","jalur_evakuasi","titik_kumpul","rambu_evakuasi",
                "simulasi_12_bulan","tim_siaga","pelatihan_guru","skor_kesiapsiagaan"]
    missing = [c for c in expected if c not in df.columns]
    if missing:
        st.error("Kolom CSV belum sesuai. Kolom yang belum ada: " + ", ".join(missing))
        st.stop()
    return df

with st.sidebar:
    st.header("⚙️ Filter & Data")
    uploaded = st.file_uploader("Unggah data SPAB (CSV)", type=["csv"])
    if uploaded:
        df = normalize(pd.read_csv(uploaded))
        st.success("Menggunakan data yang diunggah.")
    else:
        df = load_demo()
        st.info("Menggunakan data DEMO/dummy. Ganti dengan data sekolah yang tervalidasi.")
    provs = ["Semua"] + sorted(df["provinsi"].dropna().unique().tolist())
    prov = st.selectbox("Provinsi", provs)
    risks = ["Semua"] + sorted(df["tingkat_risiko"].dropna().unique().tolist())
    risk = st.selectbox("Tingkat risiko", risks)
    levels = ["Semua"] + sorted(df["jenjang"].dropna().unique().tolist())
    level = st.selectbox("Jenjang", levels)
    st.divider()
    st.caption("Catatan: data demo hanya untuk menguji fitur, bukan hasil penilaian resmi.")

filtered = df.copy()
if prov != "Semua":
    filtered = filtered[filtered["provinsi"] == prov]
if risk != "Semua":
    filtered = filtered[filtered["tingkat_risiko"] == risk]
if level != "Semua":
    filtered = filtered[filtered["jenjang"] == level]

def pct(series):
    return round(series.astype(str).str.lower().isin(["ya","baik","tersedia","lengkap"]).mean()*100) if len(series) else 0

total = len(filtered)
avg_score = round(pd.to_numeric(filtered["skor_kesiapsiagaan"], errors="coerce").mean()) if total else 0
high_risk = int((filtered["tingkat_risiko"].str.lower()=="tinggi").sum()) if total else 0
sim_pct = pct(filtered["simulasi_12_bulan"]) if total else 0
evac_pct = pct(filtered["jalur_evakuasi"]) if total else 0

st.subheader("Ringkasan kondisi")
c1,c2,c3,c4 = st.columns(4)
c1.metric("Sekolah terdata", f"{total:,}")
c2.metric("Rata-rata skor kesiapsiagaan", f"{avg_score}/100")
c3.metric("Sekolah risiko tinggi", f"{high_risk:,}")
c4.metric("Sudah simulasi 12 bulan", f"{sim_pct}%")

st.divider()
left,right = st.columns([1.15,1])
with left:
    st.subheader("Sebaran tingkat risiko")
    if total:
        risk_counts = filtered["tingkat_risiko"].value_counts().rename_axis("Tingkat risiko").reset_index(name="Jumlah sekolah")
        fig = px.pie(risk_counts, names="Tingkat risiko", values="Jumlah sekolah", hole=.55)
        fig.update_layout(margin=dict(l=10,r=10,t=20,b=10), legend_title="")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Tidak ada data untuk filter ini.")
with right:
    st.subheader("Kesiapan komponen keselamatan")
    if total:
        components = pd.DataFrame({
            "Komponen":["Jalur evakuasi","Titik kumpul","Rambu evakuasi","Tim siaga","Pelatihan guru","Simulasi"],
            "Persentase":[pct(filtered[x]) for x in ["jalur_evakuasi","titik_kumpul","rambu_evakuasi","tim_siaga","pelatihan_guru","simulasi_12_bulan"]]
        })
        fig2=px.bar(components, x="Persentase", y="Komponen", orientation="h", range_x=[0,100], text="Persentase")
        fig2.update_traces(texttemplate="%{text}%", textposition="outside")
        fig2.update_layout(margin=dict(l=10,r=30,t=20,b=10), xaxis_title="Sekolah dengan komponen tersedia (%)", yaxis_title="")
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("Tidak ada data untuk filter ini.")

st.divider()
st.subheader("Analisis skor kesiapsiagaan")
if total:
    score_df=filtered.copy()
    score_df["skor_kesiapsiagaan"]=pd.to_numeric(score_df["skor_kesiapsiagaan"],errors="coerce")
    fig3=px.histogram(score_df, x="skor_kesiapsiagaan", nbins=10, color="tingkat_risiko",
                      labels={"skor_kesiapsiagaan":"Skor kesiapsiagaan","count":"Jumlah sekolah","tingkat_risiko":"Risiko"})
    fig3.update_layout(bargap=.12)
    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Daftar sekolah")
    cols=["sekolah","jenjang","kabupaten_kota","provinsi","risiko_utama","tingkat_risiko","skor_kesiapsiagaan"]
    st.dataframe(filtered[cols].sort_values("skor_kesiapsiagaan"), use_container_width=True, hide_index=True)
    csv=filtered.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Unduh data hasil filter (CSV)", csv, "data_spab_terfilter.csv", "text/csv")
else:
    st.info("Tidak ada data untuk filter ini.")

st.divider()
st.subheader("Prioritas tindak lanjut")
if total:
    priorities=[]
    for _,r in filtered.iterrows():
        gaps=[]
        for col,label in [("jalur_evakuasi","menyediakan/mengevaluasi jalur evakuasi"),
                          ("titik_kumpul","menetapkan titik kumpul"),
                          ("rambu_evakuasi","melengkapi rambu evakuasi"),
                          ("tim_siaga","membentuk atau mengaktifkan tim siaga"),
                          ("pelatihan_guru","menyelenggarakan pelatihan guru"),
                          ("simulasi_12_bulan","melaksanakan simulasi berkala")]:
            if str(r[col]).lower() not in ["ya","baik","tersedia","lengkap"]:
                gaps.append(label)
        if str(r["tingkat_risiko"]).lower()=="tinggi" or gaps:
            priorities.append({"Sekolah":r["sekolah"],"Risiko":r["tingkat_risiko"],
                               "Prioritas": "; ".join(gaps) if gaps else "Tinjau hasil kajian risiko dan rencana mitigasi"})
    if priorities:
        st.dataframe(pd.DataFrame(priorities), use_container_width=True, hide_index=True)
    else:
        st.success("Tidak ada kesenjangan komponen yang terdeteksi pada data terpilih.")

with st.expander("📘 Definisi indikator & cara membaca"):
    st.markdown("""
    - **Skor kesiapsiagaan (0–100):** nilai yang diinput dari instrumen penilaian yang digunakan lembaga/sekolah. Dashboard tidak menghitung skor resmi secara otomatis.
    - **Tingkat risiko:** kategori hasil kajian risiko setempat (misalnya rendah, sedang, tinggi).
    - **Komponen keselamatan:** status ketersediaan jalur evakuasi, titik kumpul, rambu, tim siaga, pelatihan, dan simulasi.
    - **Prioritas tindak lanjut:** daftar komponen yang berstatus selain “Ya”. Sesuaikan istilah status pada data agar konsisten.

    Gunakan instrumen dan pedoman SPAB yang berlaku serta verifikasi data bersama pihak berwenang. Dashboard ini adalah alat bantu monitoring, bukan sertifikasi keamanan bangunan.
    """)

st.caption("Dashboard SPAB • Template analitik. Data demo bersifat fiktif dan wajib diganti sebelum digunakan untuk pelaporan.")
