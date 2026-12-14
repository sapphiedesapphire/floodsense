import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core.engine import load_assets, metrik, D
from core.theme import pal, bars
from core.ui import style_fig
import os

A = load_assets()
M = metrik()
p = pal()
R = os.path.join(D, "results")

st.markdown('<h2 style="margin:0;padding:0;font-size:26px;line-height:34px">Tentang Model</h2>', unsafe_allow_html=True)
st.caption("Random Forest hasil tuning, dilatih pada 2020-2024 dan diuji pada 2025.")

b = M["boot"]
k = st.columns(4, gap="medium")
cards = [("R² log (test 2025)", f'{M["r2_log"]:.3f}'.replace(".", ","), f'Baseline terkuat: {M["base_r2"]:.3f}'.replace(".", ",")),
         ("RMSE log (test 2025)", f'{M["rmse_log"]:.3f}'.replace(".", ","), f'Baseline terkuat: {M["base_rmse"]:.3f}'.replace(".", ",")),
         ("Akurasi kategori risiko", f'{M["akurasi"]:.3f}'.replace(".", ","), f'Tebakan mayoritas: {M["maj_akurasi"]:.3f}'.replace(".", ",")),
         ("Uji bootstrap (CI 95%)", f'{b["ci_low"]:.3f} - {b["ci_high"]:.3f}'.replace(".", ","), f'Model lebih baik di {b["persen_resample"]}% resampel')]
for c, (a, v, s) in zip(k, cards):
    with c.container(key=f"card_grow_m_{a[:5]}"):
        st.markdown(f'<div class="fs-lbl">{a}</div><div class="fs-big">{v}</div><div class="fs-sub">{s}</div>', unsafe_allow_html=True)

l, r = st.columns(2, gap="medium")
with l.container(key="card_grow_cmp"):
    st.markdown('<div class="fs-title">Perbandingan model (RMSE log, validation 2024)</div>', unsafe_allow_html=True)
    v = pd.read_csv(os.path.join(R, "perbandingan_model.csv"))
    v = v[v["subset"].str.contains("validation")].sort_values("RMSE_log")
    mx = v["RMSE_log"].max()
    cols = [p["accent"] if i == 0 else ("#B7BCC8" if "Baseline" in n else p["accent"] + "88") for i, n in enumerate(v["Model"])]
    st.markdown(bars([(n, x / mx * 100, f"{x:.3f}".replace(".", ",")) for n, x in zip(v["Model"], v["RMSE_log"])], colors=cols), unsafe_allow_html=True)
    st.markdown('<div class="fs-sub">Lebih kecil lebih baik.</div>', unsafe_allow_html=True)
with r.container(key="card_grow_shapimp"):
    st.markdown('<div class="fs-title">Fitur terpenting (SHAP)</div>', unsafe_allow_html=True)
    s = pd.read_csv(os.path.join(R, "shap_importance.csv")).rename(columns={"Unnamed: 0": "fitur"}).head(6)
    nm = {"riwayat_kec_mean": "Riwayat kecamatan", "riwayat_kab_mean": "Riwayat kab/kota", "station_elevation_m": "Elevasi pos hujan",
          "kab_kota_banjir": "Kab/kota", "latitude": "Latitude", "longitude": "Longitude", "riwayat_kab_laju": "Laju kab/kota",
          "riwayat_kec_laju": "Laju kecamatan", "rr_mm": "Curah hujan", "bulan": "Bulan", "jarak_km": "Jarak pos"}
    mx = s["persen_kontribusi"].max()
    st.markdown(bars([(nm.get(f, f), x / mx * 100, f"{x:.1f}%".replace(".", ",")) for f, x in zip(s["fitur"], s["persen_kontribusi"])]), unsafe_allow_html=True)
    st.markdown('<div class="fs-sub">Wilayah yang pernah terdampak berat cenderung terdampak lagi.</div>', unsafe_allow_html=True)

with st.container(key="card_flow"):
    st.markdown('<div class="fs-title">Alur pengembangan model</div>', unsafe_allow_html=True)
    steps = [("Data", f'3 file, {A["summary"]["total"]:,} laporan'.replace(",", ".")), ("Pembersihan", "Gabung dan seragamkan"),
             ("Fitur", "Riwayat tanpa kebocoran"), ("Split waktu", "2020-23, 2024, 2025"), ("Tuning", "Time-series CV"), ("Model akhir", "Random Forest")]
    cs = st.columns(6)
    for i, (c, (a, d)) in enumerate(zip(cs, steps)):
        c.markdown(f'<div style="background:{p["chip"]};border-radius:10px;padding:10px 12px"><div style="font-weight:700;font-size:13px">{a}</div><div class="fs-sub">{d}</div></div>', unsafe_allow_html=True)

bg = "#FFF9EC" if p["mode"] == "light" else "#2A2312"; bd = "#F0D9A8" if p["mode"] == "light" else "#5A4A1F"
tx = "#4A3A1A" if p["mode"] == "light" else "#E8D9B0"; hd = "#6B4A0A" if p["mode"] == "light" else "#F2C46B"
items = ["Model memprediksi tingkat keparahan jika banjir terjadi, bukan kemungkinan banjir terjadi.",
         "Kejadian ekstrem (ribuan rumah) cenderung diprediksi terlalu rendah.",
         "Curah hujan hanya tersedia pada hari kejadian di satu pos terdekat.",
         "Hasil sebaiknya dipakai sebagai gambaran awal untuk menentukan prioritas, lalu dikonfirmasi dengan data lapangan."]
st.markdown(f'<div style="background:{bg};border:1px solid {bd};border-radius:16px;padding:16px 22px"><div style="font-weight:600;color:{hd};margin-bottom:8px">Keterbatasan</div>'
            + "".join(f'<div style="color:{tx};font-size:13px;line-height:22px">• {i}</div>' for i in items) + '</div>', unsafe_allow_html=True)