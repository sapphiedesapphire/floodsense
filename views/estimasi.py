import datetime as dt
import folium
import pandas as pd
import streamlit as st

from core import llm
from core.engine import load_assets, daftar_kab, daftar_kec, estimasi, metrik, BATAS, LABEL
from core.theme import pal, icon, bars, badge, RISK
from core.ui import peta_dasar, tampil_peta

A = load_assets()
M = metrik()
p = pal()
kabs = daftar_kab()

if "pre_kab" in st.session_state:
    st.session_state["e_kab"] = st.session_state.pop("pre_kab")
st.session_state.setdefault("e_kab", "Kab. Bandung")

kiri, kanan = st.columns([1, 2.3], gap="medium")

with kiri:
    with st.container(key="card_form"):
        st.markdown('<div class="fs-mid">Estimasi Dampak Banjir</div><div class="fs-sub" style="margin-bottom:10px">Isi lokasi, tanggal, dan curah hujan.</div>', unsafe_allow_html=True)
        kab = st.selectbox("Kab/Kota", kabs, key="e_kab")
        kecs = daftar_kec(kab)
        pref = "Dayeuhkolot" if kab == "Kab. Bandung" else kecs[0]
        kec = st.selectbox("Kecamatan", kecs, index=kecs.index(pref) if pref in kecs else 0, key=f"e_kec_{kab}")
        tgl = st.date_input("Tanggal", value=dt.date(2026, 12, 20), key="e_tgl")
        tahu = st.checkbox("Curah hujan hari kejadian diketahui", value=True, key="e_tahu")
        rr = st.slider("Curah hujan hari kejadian (input manual), mm", 0, 350, 20, disabled=not tahu, key="e_rr")
        go_ = st.button("Hitung Estimasi", type="primary", width='stretch')
        st.markdown('<div class="fs-note">Model memperkirakan dampak jika banjir terjadi, bukan kemungkinan banjir terjadi.</div>', unsafe_allow_html=True)

    if go_ or "last" not in st.session_state:
        with st.spinner("Menghitung..."):
            st.session_state["last"] = estimasi(kab, kec, tgl, rr if tahu else None)
            st.session_state.pop("ai_teks", None)
    res = st.session_state["last"]

    with st.container(key="card_grow_mini"):
        st.markdown('<div class="fs-title">Lokasi dan pos hujan terdekat</div>', unsafe_allow_html=True)
        m = peta_dasar(res["lat"], res["lon"], 10, kontrol=True)
        folium.CircleMarker([res["lat"], res["lon"]], radius=8, color="#FFFFFF", weight=2, fill=True, fill_color=RISK[res["kategori"]], fill_opacity=1,
                            tooltip=f'{res["kec"]}').add_to(m)
        folium.CircleMarker([res["pos_lat"], res["pos_lon"]], radius=6, color="#FFFFFF", weight=2, fill=True, fill_color=p["accent"], fill_opacity=1,
                            tooltip=f'Pos {res["pos"]}').add_to(m)
        folium.PolyLine([[res["lat"], res["lon"]], [res["pos_lat"], res["pos_lon"]]], color=p["accent"], weight=2, dash_array="5 5").add_to(m)
        m.fit_bounds([[min(res["lat"], res["pos_lat"]) - .05, min(res["lon"], res["pos_lon"]) - .05],
                      [max(res["lat"], res["pos_lat"]) + .05, max(res["lon"], res["pos_lon"]) + .05]])
        tampil_peta(m, 340, key=f"peta_mini_{p['mode']}_{res['kab']}_{res['kec']}")

with kanan:
    c = st.columns(3, gap="medium")
    with c[0].container(key="card_grow_r1"):
        st.markdown(f'<div class="fs-lbl">{icon("house",20)}Estimasi rumah terendam</div><div class="fs-big">~{res["rumah"]:.0f} rumah</div>'
                    f'<div class="fs-sub">Jika banjir terjadi di lokasi ini</div>', unsafe_allow_html=True)
    with c[1].container(key="card_grow_r2"):
        st.markdown(f'<div class="fs-lbl">{icon("shield",20)}Kategori risiko</div><div style="margin:6px 0">{badge(res["kategori"])}</div>'
                    f'<div class="fs-sub">{res["kategori"]}: {BATAS[res["kategori"]]}</div>', unsafe_allow_html=True)
    with c[2].container(key="card_grow_r3"):
        st.markdown(f'<div class="fs-lbl">{icon("pin",20)}Pos hujan terdekat</div><div class="fs-mid" style="margin:6px 0;font-size:18px">{res["pos"]}</div>'
                    f'<div class="fs-sub">{res["pos_kab"]}, {res["jarak_km"]:.2f} km, elevasi {res["elevasi"]:.0f} m</div>', unsafe_allow_html=True)

    d1, d2 = st.columns(2, gap="medium")
    with d1.container(key="card_grow_prob"):
        st.markdown('<div class="fs-title">Probabilitas kategori</div>', unsafe_allow_html=True)
        st.markdown(bars([(l, res["proba"][l] * 100, f'{res["proba"][l]*100:.0f}%') for l in LABEL], colors=[RISK[l] for l in LABEL]), unsafe_allow_html=True)
        tinggi = res["proba"]["Tinggi"] * 100
        st.markdown(f'<div class="fs-sub" style="margin:2px 0 6px">Peluang kategori Tinggi {tinggi:.0f}%, jadi hasil dibaca sebagai indikator awal.</div>', unsafe_allow_html=True)
        st.markdown('<div class="fs-cat"><div class="fs-title" style="font-size:13px;margin-bottom:6px">Arti kategori</div>' + "".join(
            f'<div class="fs-sub" style="margin:4px 0;display:flex;align-items:center"><span style="display:inline-block;width:10px;height:10px;border-radius:3px;background:{RISK[l]};margin-right:10px"></span><b style="width:64px;color:{p["ink"]}">{l}</b>{BATAS[l]}</div>' for l in LABEL) + '</div>', unsafe_allow_html=True)
    with d2.container(key="card_grow_shap"):
        st.markdown('<div class="fs-title">Faktor yang memengaruhi estimasi</div>', unsafe_allow_html=True)
        sh = res.get("shap") or []
        if sh:
            mx = max(abs(v) for _, v in sh) or 1
            cols = [p["accent"] if v > 0 else ("#5B7C9E" if p["mode"] == "dark" else "#9DB0C3") for _, v in sh]
            st.markdown(bars([(n, abs(v) / mx * 100, ("+" if v > 0 else "-") + f"{abs(v):.2f}") for n, v in sh], colors=cols), unsafe_allow_html=True)
            st.markdown('<div class="fs-sub" style="margin-top:6px">Kontribusi SHAP pada skala log. Batang berwarna menaikkan estimasi, abu-abu menurunkan.</div>', unsafe_allow_html=True)
        else:
            st.caption("Penjelasan SHAP tidak tersedia untuk input ini.")

    with st.container(key="ai_box"):
        h1, h2 = st.columns([3, 1.2], vertical_alignment="center")
        h1.markdown(f'<span class="fs-title" style="color:{p["accent2"] if p["mode"]=="light" else p["accent"]}">Penjelasan AI</span> <span class="fs-pill" style="margin-left:6px">LLM</span>', unsafe_allow_html=True)
        if h2.button("Jelaskan dengan AI", key="btn_ai", width='stretch', disabled=not llm.tersedia()):
            with st.spinner("Menyusun penjelasan..."):
                st.session_state["ai_teks"] = llm.jelaskan(res, M)
        teks, src = st.session_state.get("ai_teks") or (llm.rule_text(res), "aturan")
        st.markdown(f'<div style="font-size:14px;line-height:23px">{teks}</div>', unsafe_allow_html=True)
        ket = {"gemini": "Ditulis oleh Gemini dari angka di atas.", "aturan": "",
               "aturan-batas": "Batas panggilan AI sesi ini tercapai, memakai penjelasan berbasis aturan.",
               "aturan-gagal": "AI sedang tidak tersedia, memakai penjelasan berbasis aturan."}[src]
        if ket:
            st.markdown(f'<div class="fs-note">{ket}</div>', unsafe_allow_html=True)

    with st.container(key="card_rec"):
        st.markdown('<div class="fs-title">Rekomendasi</div>', unsafe_allow_html=True)
        rc = st.columns(3, gap="large")
        for col, (ic, jd, ket) in zip(rc, llm.rekomendasi(res)):
            col.markdown(f'<div class="fs-rec"><div class="fs-ico">{icon(ic,20)}</div><div><div style="font-size:14px;font-weight:600">{jd}</div><div class="fs-sub">{ket}</div></div></div>', unsafe_allow_html=True)
        df = pd.DataFrame([{"kab_kota": res["kab"], "kecamatan": res["kec"], "tanggal": res["tanggal"], "curah_hujan_mm": res["rr_mm"],
                            "estimasi_rumah": res["rumah"], "kategori": res["kategori"], **{f"p_{l}": round(res["proba"][l], 3) for l in LABEL},
                            "pos_hujan": res["pos"], "jarak_km": res["jarak_km"]}])
        f1, f2 = st.columns([3, 1.2], vertical_alignment="center")
        f1.markdown('<div class="fs-note">Hasil ini adalah gambaran awal dari data 2020-2025 dan perlu dikonfirmasi dengan data lapangan.</div>', unsafe_allow_html=True)
        f2.download_button("Unduh CSV", df.to_csv(index=False), file_name="estimasi_floodsense.csv", mime="text/csv", width='stretch')