"""Buat requirements.txt dengan versi library yang sama seperti saat model dilatih di Colab.
Jalankan setelah menyalin data/models/features.json dari run Colab:  python make_requirements.py"""
import json
v = json.load(open("data/models/features.json"))["versions"]
lines = ["streamlit>=1.46", "streamlit-folium>=0.22", "folium>=0.17", "plotly>=5.22", "shap>=0.46", "google-genai>=1.0",
         "joblib", f"pandas=={v['pandas']}", f"numpy=={v['numpy']}", f"scikit-learn=={v['scikit-learn']}",
         f"xgboost=={v['xgboost']}", f"lightgbm=={v['lightgbm']}"]
open("requirements.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
