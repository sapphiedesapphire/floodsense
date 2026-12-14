import folium
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from folium.plugins import HeatMap

from core.engine import load_assets
from core.theme import pal, icon, bars, badge, RISK
from core.ui import style_fig, peta_dasar, tampil_peta

A = load_assets()
S, R = A["summary"], A["ringkasan"]
p = pal()

st.markdown(f'<div class="fs-info">{icon("info")}<span><b>Musim hujan November sampai April:</b> {S["persen_musim_hujan"]}% laporan banjir terjadi pada periode ini.</span>'
            f'<span class="fs-pill">Data historis {S["periode"]}</span></div>', unsafe_allow_html=True)

k = st.columns(4)
kpi = [("Total laporan banjir", f'{S["total"]:,}'.replace(",", "."), S["periode"]),
       ("Kab/kota terdampak", str(S["n_kabkota"]), "Provinsi Jawa Barat"),
       ("Median rumah terendam", f'{S["median_rumah"]:.0f}', "per laporan"),
       ("Kejadian musim hujan", f'{S["persen_musim_hujan"]}%', "November sampai April")]
for c, (a, b, d) in zip(k, kpi):
    with c.container(key=f"card_grow_kpi_{a[:4]}"):
        st.markdown(f'<div class="fs-lbl">{a}</div><div class="fs-big">{b}</div><div class="fs-sub">{d}</div>', unsafe_allow_html=True)

kiri, kanan = st.columns([2.1, 1], gap="medium")

with kiri:
    with st.container(key="card_peta"):
        top5 = R.nlargest(5, "median_rumah")
        st.markdown(f'<div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:8px">'
                    f'<span class="fs-title" style="margin:0">Sebaran laporan banjir {S["periode"]}</span>'
                    f'<span class="fs-warn">{icon("warn",16)}5 kab/kota median tertinggi: {", ".join(top5["kab_kota_banjir"].str.replace("Kab. ","").str.replace("Kota ","Kota "))}</span></div>',
                    unsafe_allow_html=True)
        m = peta_dasar()
        w = A["wil"].merge(A["r_kec"].reset_index(), on=["kab_kota_banjir", "sub_district"], how="inner")
        w["rata_log"] = w["jumlah"] / w["n"]
        pts = w[["lat", "lon", "rata_log"]].dropna().values.tolist()
        mx = max(r[2] for r in pts)
        HeatMap([[a, b, c / mx] for a, b, c in pts], radius=24, blur=22, min_opacity=0.3, gradient=p["heat"]).add_to(m)
        for r in R.itertuples():
            folium.CircleMarker(
                [r.lat, r.lon], radius=5, color=p["accent"], weight=2, fill=True, fill_color="#FFFFFF", fill_opacity=1,
                tooltip=folium.Tooltip(f"<b>{r.kab_kota_banjir}</b><br>{r.jumlah_kejadian} kejadian<br>median {r.median_rumah:.0f} rumah, rata-rata {r.rata_rata_rumah:.0f}")).add_to(m)
        m.fit_bounds([[R.lat.min() - 0.15, R.lon.min() - 0.15], [R.lat.max() + 0.15, R.lon.max() + 0.15]])
        tampil_peta(m, 440, key=f"peta_dash_{p['mode']}")
        st.markdown(f'<div class="fs-sub" style="display:flex;align-items:center;gap:10px">Dampak rendah'
                    f'<span style="width:140px;height:10px;border-radius:5px;background:linear-gradient(90deg,{",".join(p["heat"].values())})"></span>tinggi'
                    f'<span style="margin-left:auto">Heatmap: rata-rata log rumah terendam per kecamatan (riwayat 2020-2025)</span></div>', unsafe_allow_html=True)

    c1, c2 = st.columns([3, 2], gap="medium")
    with c1, st.container(key="card_grow_tahun"):
        st.markdown('<div class="fs-title">Jumlah kejadian per tahun</div>', unsafe_allow_html=True)
        yrs = list(S["per_tahun"].keys()); vals = list(S["per_tahun"].values())
        fig = go.Figure(go.Bar(x=yrs, y=vals, text=[f"{v:,}".replace(",", ".") for v in vals], textposition="outside",
                               marker=dict(color=vals, colorscale=[[0, p["grad_b"]], [1, p["grad_a"]]], line=dict(width=0)), cliponaxis=False))
        fig = style_fig(fig, 190); fig.update_yaxes(visible=False); fig.update_layout(margin=dict(t=18, b=4))
        st.plotly_chart(fig, width='stretch', config={"displayModeBar": False})
    with c2, st.container(key="card_grow_top"):
        st.markdown('<div class="fs-title">Median rumah terendam tertinggi</div>', unsafe_allow_html=True)
        t = R.nlargest(6, "median_rumah")
        cols = ["#D93636", "#F08A24", "#F08A24", "#F2A93B", "#F2A93B", "#F2A93B"]
        st.markdown(bars([(r.kab_kota_banjir, r.median_rumah / t.median_rumah.max() * 100, f"{r.median_rumah:g}".replace(".", ",")) for r in t.itertuples()], colors=cols),
                    unsafe_allow_html=True)

with kanan:
    with st.container(key="card_panel"):
        st.markdown('<div class="fs-title">Ringkasan wilayah</div>', unsafe_allow_html=True)
        kab = st.selectbox("Kab/kota", list(R["kab_kota_banjir"]), index=int(R.index[R.kab_kota_banjir == "Kab. Cirebon"][0]), key="dash_kab")
        r = R[R.kab_kota_banjir == kab].iloc[0]
        a, b = st.columns(2)
        a.markdown(f'<div class="fs-lbl">Kejadian</div><div class="fs-mid">{int(r.jumlah_kejadian)}</div>', unsafe_allow_html=True)
        b.markdown(f'<div class="fs-lbl">Median rumah</div><div class="fs-mid">{r.median_rumah:g}</div>', unsafe_allow_html=True)
        a.markdown(f'<div class="fs-lbl">Rata-rata rumah</div><div class="fs-mid">{r.rata_rata_rumah:.0f}</div>', unsafe_allow_html=True)
        b.markdown(f'<div class="fs-lbl">Kejadian di atas 100 rumah</div><div class="fs-mid">{r.persen_di_atas_100:.0f}%</div>', unsafe_allow_html=True)
        st.markdown('<div class="fs-note" style="margin:8px 0">Angka di sini dihitung langsung dari riwayat laporan banjir, tanpa melalui model.</div>', unsafe_allow_html=True)
        if st.button("Hitung estimasi untuk wilayah ini", type="primary", width='stretch'):
            st.session_state["pre_kab"] = kab
            st.switch_page("views/estimasi.py")

    last = st.session_state.get("last")
    with st.container(key="card_grow_last"):
        st.markdown('<div class="fs-title">Estimasi terakhir</div>', unsafe_allow_html=True)
        if not last:
            st.markdown('<div class="fs-sub">Belum ada estimasi. Pilih lokasi di halaman Estimasi untuk melihat perkiraan jumlah rumah terendam, peluang tiap kategori, dan pos hujan terdekat.</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="fs-mid">{last["kec"]}, {last["kab"]}</div><div class="fs-sub">{last["tanggal"]}</div>'
                        f'<div class="fs-big" style="margin-top:6px">~{last["rumah"]:.0f} rumah</div>'
                        f'<div style="margin-top:8px">{badge(last["kategori"])}</div>', unsafe_allow_html=True)
            st.markdown('<div class="fs-title" style="font-size:13px;margin-top:6px">Peluang tiap kategori</div>'
                        + bars([(l, last["proba"][l] * 100, f'{last["proba"][l]*100:.0f}%') for l in ["Rendah", "Sedang", "Tinggi"]],
                               colors=[RISK[l] for l in ["Rendah", "Sedang", "Tinggi"]]), unsafe_allow_html=True)
            st.markdown(f'<div class="fs-lbl">{icon("pin",16)}Pos hujan terdekat: {last["pos"]}, {last["jarak_km"]:.2f} km</div>', unsafe_allow_html=True)
        if st.button("Buka halaman Estimasi", key="btn_to_est", width='stretch'):
            st.switch_page("views/estimasi.py")