import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="SPAB Indonesia",page_icon="🏫",layout="wide")
st.markdown("""<style>.stApp{background:#f4f7f6}.block-container{padding-top:1.2rem}[data-testid="stMetric"]{background:white;border:1px solid #e3eae7;padding:14px;border-radius:13px}.hero{padding:22px;border-radius:16px;background:linear-gradient(110deg,#063b32,#087f5b);color:white}</style>""",unsafe_allow_html=True)
DATA=Path(__file__).parent/"spab_demo_indonesia.csv"
@st.cache_data
def load_demo(): return pd.read_csv(DATA)
with st.sidebar:
    st.title("⚙️ Filter SPAB")
    up=st.file_uploader("Unggah data SPAB (CSV)",type=["csv"])
    df=pd.read_csv(up) if up else load_demo()
    if not up: st.info("Data bawaan adalah data demo sintetis, bukan statistik resmi.")
    provs=["Seluruh Indonesia"]+sorted(df.provinsi.dropna().unique().tolist())
    prov=st.selectbox("Provinsi",provs)
    regions=["Semua kawasan"]+sorted(df.wilayah.dropna().unique().tolist()) if "wilayah" in df else ["Semua kawasan"]
    region=st.selectbox("Kawasan",regions)
view=df.copy()
if prov!="Seluruh Indonesia": view=view[view.provinsi==prov]
if region!="Semua kawasan" and "wilayah" in view: view=view[view.wilayah==region]
st.markdown("<div class='hero'><h1>🏫 Dashboard SPAB Indonesia</h1><p>Monitoring risiko, keamanan fasilitas, dan kesiapsiagaan sekolah di 38 provinsi.</p></div>",unsafe_allow_html=True)
t1,t2,t3,t4,t5=st.tabs(["📊 Ringkasan","⚠️ Analisis Risiko","🏫 Data Provinsi","🎮 Game Simulasi","📘 Panduan"])
with t1:
    st.subheader("Ringkasan")
    a,b,c,d=st.columns(4)
    a.metric("Sekolah terdata (demo)",f"{int(view.sekolah_terdata.sum()):,}")
    b.metric("Provinsi ditampilkan",f"{view.provinsi.nunique()}/38")
    c.metric("Rata-rata skor kesiapsiagaan",f"{view.skor_kesiapsiagaan.mean():.1f}/100")
    d.metric("Rata-rata cakupan simulasi",f"{view.simulasi_pct.mean():.1f}%")
    st.caption("Seluruh angka bawaan adalah data sintetis untuk demonstrasi, bukan data resmi.")
    left,right=st.columns(2)
    with left:
        st.markdown("#### Skor kesiapsiagaan per provinsi")
        fig=px.bar(view.sort_values("skor_kesiapsiagaan"),x="skor_kesiapsiagaan",y="provinsi",orientation="h",color="skor_kesiapsiagaan",color_continuous_scale="Teal",range_x=[0,100])
        fig.update_layout(height=700,coloraxis_showscale=False)
        st.plotly_chart(fig,use_container_width=True)
    with right:
        st.markdown("#### Perbandingan jumlah sekolah (ilustrasi)")
        fig=px.treemap(view,path=["wilayah","provinsi"],values="sekolah_terdata",color="risiko_tinggi",color_continuous_scale="OrRd")
        fig.update_layout(height=700)
        st.plotly_chart(fig,use_container_width=True)
with t2:
    st.subheader("Eksplorasi risiko bencana")
    l,r=st.columns(2)
    counts=view.risiko_utama.value_counts().rename_axis("Jenis risiko").reset_index(name="Jumlah provinsi")
    with l: st.plotly_chart(px.pie(counts,names="Jenis risiko",values="Jumlah provinsi",hole=.5),use_container_width=True)
    with r: st.plotly_chart(px.scatter(view,x="risiko_tinggi",y="skor_kesiapsiagaan",size="sekolah_terdata",color="risiko_utama",hover_name="provinsi",labels={"risiko_tinggi":"Indikator risiko tinggi (demo)","skor_kesiapsiagaan":"Skor (demo)"}),use_container_width=True)
    st.markdown("#### Ketersediaan komponen kesiapsiagaan")
    comp=pd.DataFrame({"Komponen":["Jalur evakuasi","Titik kumpul","Rambu","Simulasi"],"Cakupan (%)":[view[c].mean() for c in ["jalur_evakuasi_pct","titik_kumpul_pct","rambu_pct","simulasi_pct"]]})
    st.plotly_chart(px.bar(comp,x="Komponen",y="Cakupan (%)",range_y=[0,100],text_auto=".1f"),use_container_width=True)
    st.warning("Gunakan kajian risiko dan data terverifikasi untuk keputusan nyata. Grafik ini hanya demonstrasi.")
with t3:
    st.subheader("Direktori 38 provinsi")
    st.dataframe(view,use_container_width=True,hide_index=True)
    st.download_button("⬇️ Unduh data yang ditampilkan",view.to_csv(index=False).encode(), "spab_indonesia.csv","text/csv")
with t4:
    st.subheader("🎮 Misi Siaga Sekolah")
    st.write("Jawab skenario singkat. Jawaban tepat memperoleh 10 poin.")
    missions=[
    ("Gempa bumi","Kamu sedang belajar ketika kelas mulai berguncang. Apa tindakan awal paling aman?",["Berlari ke tangga saat guncangan","Merunduk, berlindung di bawah meja kokoh, dan berpegangan","Berdiri dekat jendela"],1,"Lindungi kepala dan tubuh, jauhi kaca, dan tunggu guncangan berhenti sebelum evakuasi sesuai arahan."),
    ("Banjir","Air mulai menggenangi halaman sekolah. Apa prioritasnya?",["Menuju tempat lebih tinggi melalui rute aman","Menerobos arus banjir","Pergi ke ruang bawah tanah"],0,"Ikuti rencana evakuasi menuju tempat lebih tinggi. Jangan menerobos arus banjir."),
    ("Kebakaran","Alarm berbunyi dan asap terlihat di koridor. Apa yang dilakukan?",["Gunakan lift","Evakuasi tertib melalui jalur aman menuju titik kumpul","Kembali mengambil tas"],1,"Jangan gunakan lift atau kembali mengambil barang. Lakukan pendataan di titik kumpul."),
    ("Tsunami","Sekolah pesisir merasakan gempa kuat dan lama. Apa tindakan tepat?",["Segera evakuasi ke tempat tinggi/menjauh dari pantai sesuai rute","Pergi ke pantai melihat laut","Menunggu video viral"],0,"Gempa kuat atau lama di pesisir adalah peringatan alami. Segera menuju tempat tinggi dan ikuti informasi resmi."),
    ("Longsor","Retakan tanah muncul di lereng dekat sekolah setelah hujan. Apa tindakan aman?",["Mendekati retakan untuk merekam","Menjauh, melapor, dan ikuti arahan evakuasi","Tetap beraktivitas"],1,"Jauhi lereng yang menunjukkan tanda pergerakan tanah dan laporkan kepada petugas.")
    ]
    if "mission" not in st.session_state: st.session_state.mission=0
    if "score" not in st.session_state: st.session_state.score=0
    if "answered" not in st.session_state: st.session_state.answered={}
    n=st.session_state.mission
    if n>=len(missions):
        st.success(f"Misi selesai! Skor: {st.session_state.score}/50")
        if st.button("🔄 Main lagi"):
            st.session_state.mission=0; st.session_state.score=0; st.session_state.answered={}; st.rerun()
    else:
        hazard,q,opts,correct,why=missions[n]
        st.progress(n/len(missions),text=f"Misi {n+1} dari {len(missions)}")
        st.info(f"**Skenario {hazard}:** {q}")
        choice=st.radio("Pilih tindakan:",opts,key=f"answer_{n}")
        if n not in st.session_state.answered:
            if st.button("Periksa jawaban",type="primary"):
                ok=opts.index(choice)==correct
                st.session_state.answered[n]=(ok,why)
                if ok: st.session_state.score+=10
                st.rerun()
        else:
            ok,why=st.session_state.answered[n]
            st.success("Benar! +10 poin." if ok else "Belum tepat. Pelajari penjelasannya.")
            st.write(why)
            if st.button("Misi berikutnya"):
                st.session_state.mission+=1; st.rerun()
        st.metric("Skor sementara",f"{st.session_state.score} poin")
    with st.expander("Catatan keselamatan"):
        st.write("Game ini latihan pengetahuan dasar, bukan pengganti SOP sekolah, latihan evakuasi, pelatihan resmi, atau arahan petugas. Ikuti prosedur sesuai kondisi setempat.")
with t5:
    st.subheader("Panduan penggunaan")
    st.markdown("""- Pilih provinsi/kawasan melalui sidebar.
- Ringkasan menampilkan indikator agregat dan grafik interaktif.
- Analisis Risiko membandingkan jenis bahaya dan komponen kesiapsiagaan.
- Data Provinsi menampilkan tabel dan dapat diunduh.
- Game Simulasi menguji pengetahuan respons bencana.
- Unggah CSV terverifikasi untuk mengganti data demo.

**Data bawaan:** mencakup daftar 38 provinsi, tetapi seluruh nilai jumlah sekolah, risiko, cakupan fasilitas, dan skor adalah sintetis/ilustratif. Bukan statistik resmi dan tidak boleh digunakan untuk pemeringkatan atau keputusan kebijakan.

Kolom CSV: `provinsi`, `wilayah`, `sekolah_terdata`, `risiko_utama`, `risiko_tinggi`, `jalur_evakuasi_pct`, `titik_kumpul_pct`, `rambu_pct`, `simulasi_pct`, `skor_kesiapsiagaan`.""")
st.caption("Dashboard SPAB Indonesia • Template edukasi dan monitoring dengan data demo.")
