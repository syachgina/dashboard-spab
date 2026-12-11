# Dashboard SPAB

Template dashboard monitoring Satuan Pendidikan Aman Bencana menggunakan Streamlit.

## Menjalankan secara lokal
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy dengan GitHub + Streamlit Community Cloud
1. Buat repository GitHub.
2. Upload seluruh isi folder ini (app.py, requirements.txt, dan folder data).
3. Buka https://share.streamlit.io/
4. Hubungkan GitHub, pilih repository, branch `main`, dan file utama `app.py`.
5. Deploy.

## Data
`data/spab_demo.csv` berisi data fiktif untuk demonstrasi. Jangan gunakan untuk pelaporan resmi.
Unggah CSV milik sendiri melalui sidebar. Pertahankan nama kolom yang sama dengan file demo.

## Catatan indikator
Skor kesiapsiagaan harus berasal dari instrumen penilaian yang disepakati/berlaku. Dashboard ini tidak menerbitkan sertifikasi atau menentukan keamanan bangunan.
