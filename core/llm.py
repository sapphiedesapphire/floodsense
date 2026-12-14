"""Penjelasan hasil: Gemini bila ada API key, jika tidak (atau gagal) memakai teks berbasis aturan.
LLM hanya menerima angka dari aplikasi dan tidak ikut menghitung apa pun."""
import streamlit as st

MAX_CALL = 5          # batas panggilan Gemini per sesi
MAX_TOKEN = 400


def _kunci():
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        return ""


def tersedia():
    return bool(_kunci())


def _arah(v):
    return "menaikkan" if v > 0 else "menurunkan"


def rule_text(res):
    """Penjelasan berbasis aturan (fallback, selalu tersedia)."""
    p = res["proba"]
    kat = res["kategori"]
    tinggi = round(p["Tinggi"] * 100)
    kal = [f"Estimasi sekitar {res['rumah']:.0f} rumah terendam jika banjir terjadi di {res['kec']}, {res['kab']}, "
           f"masuk kategori {kat}."]
    if kat != "Tinggi" and tinggi >= 20:
        kal.append(f"Peluang kategori Tinggi tetap {tinggi}%, jadi hasil ini dibaca sebagai indikator awal, bukan kepastian.")
    elif kat == "Tinggi":
        kal.append(f"Peluang kategori Tinggi mencapai {tinggi}%, sehingga wilayah ini layak diprioritaskan.")
    sh = res.get("shap") or []
    if sh:
        top = sh[0]
        kal.append(f"Faktor paling berpengaruh adalah {top[0].lower()}, yang {_arah(top[1])} estimasi.")
        rr = [s for s in sh if s[0] == "Curah hujan"]
        if rr and res.get("rr_mm") is not None:
            kal.append(f"Curah hujan {res['rr_mm']:.0f} mm {_arah(rr[0][1])} hasil secara terbatas, karena model lebih dipengaruhi riwayat wilayah dan elevasi.")
    return " ".join(kal)


def _prompt(res, metrik):
    sh = ", ".join(f"{n} ({'naik' if v > 0 else 'turun'}, {abs(v):.2f})" for n, v in (res.get("shap") or [])[:4]) or "tidak tersedia"
    rr = "tidak diisi" if res.get("rr_mm") is None else f"{res['rr_mm']:.0f} mm"
    return f"""Kamu menjelaskan hasil model machine learning kepada pembaca awam di Indonesia.
Gunakan HANYA angka di bawah ini. Jangan menambah fakta, angka, nama tempat, atau saran di luar data. Jangan menyebut cuaca atau prakiraan.
Model memperkirakan dampak (jumlah rumah terendam) JIKA banjir terjadi, bukan kemungkinan banjir terjadi.
Tulis 3 sampai 4 kalimat bahasa Indonesia yang jelas, tanpa daftar dan tanpa tanda pisah panjang.

Lokasi: {res['kec']}, {res['kab']}
Tanggal: {res['tanggal']}; curah hujan hari kejadian: {rr}
Estimasi rumah terendam: {res['rumah']:.1f}
Kategori risiko: {res['kategori']} (Rendah sampai 10 rumah, Sedang 11 sampai 100, Tinggi lebih dari 100)
Probabilitas kategori: Rendah {res['proba']['Rendah']*100:.0f}%, Sedang {res['proba']['Sedang']*100:.0f}%, Tinggi {res['proba']['Tinggi']*100:.0f}%
Faktor utama (SHAP, skala log): {sh}
Kualitas model: R2 log uji 2025 = {metrik['r2_log']:.3f}, akurasi kategori = {metrik['akurasi']:.3f}. Sebutkan bahwa hasil adalah indikator awal."""


def jelaskan(res, metrik):
    """Kembalikan (teks, sumber). sumber: 'gemini' atau 'aturan'."""
    n = st.session_state.get("llm_calls", 0)
    if not tersedia() or n >= MAX_CALL:
        return rule_text(res), "aturan" + ("-batas" if n >= MAX_CALL and tersedia() else "")
    try:
        from google import genai
        from google.genai import types
        model = st.secrets.get("GEMINI_MODEL", "gemini-2.5-flash")
        client = genai.Client(api_key=_kunci())
        r = client.models.generate_content(
            model=model, contents=_prompt(res, metrik),
            config=types.GenerateContentConfig(max_output_tokens=MAX_TOKEN, temperature=0.3))
        txt = (r.text or "").strip()
        if not txt:
            raise ValueError("respons kosong")
        st.session_state["llm_calls"] = n + 1
        return txt, "gemini"
    except Exception:
        return rule_text(res), "aturan-gagal"


def rekomendasi(res):
    """Tiga saran berbasis aturan sesuai kategori (bukan keluaran LLM)."""
    kat = res["kategori"]
    pos = res["pos"]
    if kat == "Tinggi":
        return [("pin", "Pantau pos hujan terdekat", f"Pantau curah hujan di pos {pos} dan siagakan peringatan dini."),
                ("people", "Koordinasi dengan perangkat desa", "Prioritaskan wilayah ini untuk kesiapsiagaan dan logistik."),
                ("route", "Siapkan jalur evakuasi", "Tetapkan titik kumpul dan jalur aman sebelum hujan lebat.")]
    if kat == "Sedang":
        return [("pin", "Pantau pos hujan terdekat", f"Cek curah hujan di pos {pos} saat hujan meningkat."),
                ("people", "Koordinasi dengan perangkat desa", "Perbarui data warga dan titik rawan genangan."),
                ("route", "Siapkan jalur evakuasi", "Pastikan jalur dan titik kumpul sudah diketahui warga.")]
    return [("pin", "Pantau pos hujan terdekat", f"Cek curah hujan di pos {pos} saat hujan meningkat."),
            ("people", "Koordinasi dengan perangkat desa", "Prioritaskan wilayah yang punya riwayat banjir."),
            ("route", "Siapkan jalur evakuasi", "Tentukan titik kumpul dan jalur aman lebih awal.")]
