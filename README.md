# FloodSense

Aplikasi: https://floodsense-grup7.streamlit.app

Estimasi dampak banjir (jumlah rumah terendam) di Jawa Barat dari data historis 2020-2025.
Aplikasi memperkirakan dampak JIKA banjir terjadi. Bukan prakiraan cuaca dan bukan prediksi kejadian banjir.

Proyek Akhir Celerates Acceleration Mastery Program (CAMP), Data Science & Generative AI.

## Fitur
- **Dashboard:** ringkasan data 2020-2025, peta sebaran laporan banjir, dan ringkasan per kabupaten/kota.
- **Estimasi:** estimasi jumlah rumah terendam, kategori risiko (Rendah sampai 10 rumah, Sedang 11-100, Tinggi lebih dari 100), faktor pengaruh (SHAP), dan penjelasan bahasa alami.
- **Tentang Model:** ringkasan model, hasil evaluasi, dan keterbatasan.

## Model dan data
- Data: Flood Event and Daily Rainfall Data Records across West Java, Indonesia (2020-2025), Mendeley Data, doi 10.17632/d7j3s64vvr.4.
- Model regresi: Random Forest (tuned) pada target log1p(jumlah rumah terendam), dilatih pada 2020-2024, diuji pada 2025.
- Model kategori risiko: Random Forest Classifier.
- Fitur riwayat banjir dihitung hanya dari kejadian sebelum tanggal kejadian (tanpa data leakage).
- Hasil adalah indikator awal dan perlu dikonfirmasi dengan data lapangan.

## Struktur
```
app.py                  navigasi + tema
views/                  dashboard.py, estimasi.py, model.py
core/                   theme.py (CSS), engine.py (model + SHAP), llm.py (Gemini + cadangan aturan), ui.py
data/models/            best_model.joblib, risk_classifier.joblib, features.json, risk_thresholds.json
data/app_assets/        stations.csv, wilayah_ref.csv, riwayat_*.csv, ringkasan_kabkota.csv, riwayat_global.json
data/results/           hasil evaluasi dari notebook
```

## Jalankan lokal
```
python -m venv .venv
.venv\Scripts\activate          (Windows)   |   source .venv/bin/activate (Mac/Linux)
pip install -r requirements.txt
streamlit run app.py
```

## Tema terang / gelap
Ikuti pengaturan Streamlit: menu titik tiga (kanan atas), Settings, Theme.

## Penjelasan AI (Gemini)
Tanpa kunci API, aplikasi tetap berjalan dengan penjelasan berbasis aturan. Untuk mengaktifkan Gemini:
- Lokal: salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`, lalu isi `GEMINI_API_KEY`.
- Streamlit Cloud: Manage app, Settings, Secrets, tempel isi yang sama.
- Jangan commit `secrets.toml` (sudah ada di `.gitignore`).
- Batas: 5 panggilan per sesi dan maksimal 400 token. Jika gagal atau kuota habis, aplikasi memakai penjelasan aturan.

## Deploy ke Streamlit Community Cloud
1. Push repositori ke GitHub.
2. share.streamlit.io, New app, pilih repositori, cabang `main`, berkas utama `app.py`.
3. Advanced settings: pilih versi Python, lalu isi Secrets.
4. Jika muncul error versi scikit-learn, samakan `requirements.txt` dengan `data/models/features.json`.