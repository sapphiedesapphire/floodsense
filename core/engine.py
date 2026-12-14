"""Memuat artefak model dan menghitung estimasi. Logikanya sama dengan fungsi
prediksi_rumah_terendam() di notebook (bagian uji inferensi)."""
import json
import os
from functools import lru_cache

import numpy as np
import pandas as pd
import joblib
import streamlit as st

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(BASE, "data")
LABEL = ["Rendah", "Sedang", "Tinggi"]
BATAS = {"Rendah": "sampai 10 rumah", "Sedang": "11 sampai 100 rumah", "Tinggi": "lebih dari 100 rumah"}

GROUPS = {
    "Riwayat kecamatan": ["riwayat_kec_mean", "riwayat_kec_laju"],
    "Riwayat kab/kota": ["riwayat_kab_mean", "riwayat_kab_laju"],
    "Elevasi pos hujan": ["station_elevation_m"],
    "Lokasi (kab/kota, koordinat)": ["kab_kota_banjir", "latitude", "longitude"],
    "Curah hujan": ["rr_mm", "rr_mm_hilang"],
    "Waktu (bulan, musim)": ["bulan", "musim_hujan"],
    "Jarak ke pos hujan": ["jarak_km", "pos_lintas_wilayah"],
}


def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0088
    p1, p2 = np.radians(lat1), np.radians(lat2)
    h = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(h))


@st.cache_resource(show_spinner="Memuat model...")
def load_assets():
    model = joblib.load(os.path.join(D, "models", "best_model.joblib"))
    clf = joblib.load(os.path.join(D, "models", "risk_classifier.joblib"))
    info = json.load(open(os.path.join(D, "models", "features.json")))
    A = os.path.join(D, "app_assets")
    a = dict(
        model=model, clf=clf, info=info,
        stasiun=pd.read_csv(os.path.join(A, "stations.csv")),
        wil=pd.read_csv(os.path.join(A, "wilayah_ref.csv")),
        r_kab=pd.read_csv(os.path.join(A, "riwayat_kab.csv")).set_index("kab_kota_banjir"),
        r_kec=pd.read_csv(os.path.join(A, "riwayat_kec.csv")).set_index(["kab_kota_banjir", "sub_district"]),
        g_mean=json.load(open(os.path.join(A, "riwayat_global.json")))["global_mean_log"],
        ringkasan=pd.read_csv(os.path.join(A, "ringkasan_kabkota.csv")),
        summary=json.load(open(os.path.join(D, "summary.json"))),
        metrics=json.load(open(os.path.join(D, "metrics.json"))),
    )
    return a


@st.cache_resource(show_spinner=False)
def _explainer():
    import shap
    return shap.TreeExplainer(load_assets()["model"].named_steps["model"])


def daftar_kab():
    return sorted(load_assets()["wil"]["kab_kota_banjir"].unique())


def daftar_kec(kab):
    w = load_assets()["wil"]
    return sorted(w.loc[w["kab_kota_banjir"] == kab, "sub_district"].unique())


def _shap_grup(x):
    a = load_assets()
    pre, reg = a["model"].named_steps["preprocessor"], a["model"].named_steps["model"]
    xt = pre.transform(x)
    sv = _explainer().shap_values(xt)[0]
    nama = [n.split("__", 1)[1] for n in pre.get_feature_names_out()]
    base = {}
    for n, v in zip(nama, sv):
        n0 = "kab_kota_banjir" if n.startswith("kab_kota_banjir_") else n
        base[n0] = base.get(n0, 0.0) + float(v)
    out = []
    for g, cols in GROUPS.items():
        out.append((g, sum(base.get(c, 0.0) for c in cols)))
    out.sort(key=lambda t: abs(t[1]), reverse=True)
    return out


def estimasi(kab, kec, tanggal, rr_mm=None, hitung_shap=True):
    a = load_assets()
    info, wil, stasiun = a["info"], a["wil"], a["stasiun"]
    w = wil[(wil["kab_kota_banjir"] == kab) & (wil["sub_district"] == kec)]
    w = w if len(w) else wil[wil["kab_kota_banjir"] == kab]
    lat, lon = float(w["lat"].mean()), float(w["lon"].mean())
    jarak_all = haversine(lat, lon, stasiun["latitude"].values, stasiun["longitude"].values)
    i = int(np.argmin(jarak_all))
    pos, jarak = stasiun.iloc[i], float(jarak_all[i])
    k = info["prior_k"]
    tgl = pd.Timestamp(tanggal)
    hari = max((tgl - pd.Timestamp(info["laju_origin"])).days, info["laju_min_hari"])
    r_kab, r_kec = a["r_kab"], a["r_kec"]
    n_kab, s_kab = (r_kab.loc[kab, ["n", "jumlah"]] if kab in r_kab.index else (0, 0))
    n_kec, s_kec = (r_kec.loc[(kab, kec), ["n", "jumlah"]] if (kab, kec) in r_kec.index else (0, 0))
    m_kab = (s_kab + k * a["g_mean"]) / (n_kab + k)
    m_kec = (s_kec + k * m_kab) / (n_kec + k)
    x = pd.DataFrame([{
        "rr_mm": np.nan if rr_mm is None else rr_mm, "jarak_km": jarak, "station_elevation_m": pos["elevation_m"],
        "latitude": lat, "longitude": lon, "bulan": tgl.month, "musim_hujan": int(tgl.month in [11, 12, 1, 2, 3, 4]),
        "rr_mm_hilang": int(rr_mm is None), "pos_lintas_wilayah": int(pos["district"] != kab),
        "riwayat_kab_laju": n_kab / hari * 365, "riwayat_kec_laju": n_kec / hari * 365,
        "riwayat_kab_mean": m_kab, "riwayat_kec_mean": m_kec, "kab_kota_banjir": kab,
    }])[info["numeric_features"] + info["categorical_features"]]
    rumah = float(np.expm1(max(float(a["model"].predict(x)[0]), 0)))
    proba = dict(zip(a["clf"].classes_, a["clf"].predict_proba(x)[0]))
    proba = {l: float(proba.get(l, 0.0)) for l in LABEL}
    res = {
        "kab": kab, "kec": kec, "tanggal": str(tgl.date()), "rr_mm": rr_mm,
        "rumah": round(rumah, 1), "kategori": max(proba, key=proba.get), "proba": proba,
        "pos": pos["name"], "pos_kab": pos["district"], "jarak_km": round(jarak, 2), "elevasi": float(pos["elevation_m"]),
        "lat": lat, "lon": lon, "pos_lat": float(pos["latitude"]), "pos_lon": float(pos["longitude"]),
        "n_kec": int(n_kec), "n_kab": int(n_kab), "riwayat_kec_n": int(n_kec),
        "shap": [],
    }
    if hitung_shap:
        try:
            res["shap"] = _shap_grup(x)
        except Exception as e:  # SHAP bersifat tambahan, jangan menjatuhkan aplikasi
            res["shap_error"] = str(e)
    return res


@st.cache_data
def metrik():
    R = os.path.join(D, "results")
    t = pd.read_csv(os.path.join(R, "hasil_test_model_final.csv")).set_index("Model")
    fin = t[t.index.str.contains("Final")].iloc[0]
    base = t.loc["Baseline (Mean log1p)"]
    k = pd.read_csv(os.path.join(R, "hasil_kategori_risiko.csv")).set_index("Pendekatan")
    clf = k[k.index.str.contains("Classifier")].iloc[0]
    maj = k[k.index.str.contains("mayoritas")].iloc[0]
    return dict(r2_log=float(fin["R2_log"]), rmse_log=float(fin["RMSE_log"]), mae=float(fin["MAE"]),
                base_r2=float(base["R2_log"]), base_rmse=float(base["RMSE_log"]),
                akurasi=float(clf["akurasi"]), f1=float(clf["macro_F1"]), maj_akurasi=float(maj["akurasi"]),
                boot=load_assets()["metrics"]["bootstrap"])
