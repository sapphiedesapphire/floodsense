"""Palet warna dan CSS FloodSense. Tema mengikuti pengaturan Streamlit (Settings > Theme)."""
import streamlit as st

LIGHT = dict(
    mode="light", bg="#F2F7FA", ink="#14202E", sub="#5B6B7D", accent="#0E7490", accent2="#0B5568",
    card_from="#D6ECF3", card_to="#FFFFFF", border="#CFE3EC", shadow="0 4px 16px rgba(14,116,144,0.14)",
    bar_from="#0B5568", bar_to="#0E7490", track="#EDF1F6", chip="#EAF3F7",
    info_bg="#E3F3F7", info_bd="#BFE0EA", ai_bg="#EAF6F9", warn_bg="#FFF3D6", warn_bd="#F0D9A8", warn_ink="#6B4A0A",
    grad_a="#22B8D6", grad_b="#0B5568", plotly="plotly_white", basemap="Canvas/World_Light_Gray_Base",
    heat={0.2: "#F6E27A", 0.55: "#F08A24", 1.0: "#D93636"},
)
DARK = dict(
    mode="dark", bg="#0B1626", ink="#E8EEF5", sub="#93A4B8", accent="#3CC4DE", accent2="#22B8D6",
    card_from="#1F4466", card_to="#12233A", border="#223751", shadow="0 4px 18px rgba(0,0,0,0.35)",
    bar_from="#0F4660", bar_to="#12233A", track="#1B2E47", chip="#163C4F",
    info_bg="#0F2E3D", info_bd="#1F5568", ai_bg="#0F2E3D", warn_bg="#2A2312", warn_bd="#5A4A1F", warn_ink="#F2C46B",
    grad_a="#3CC4DE", grad_b="#0F4660", plotly="plotly_dark", basemap="Canvas/World_Dark_Gray_Base",
    heat={0.2: "#F6E27A", 0.55: "#F08A24", 1.0: "#E5484D"},
)
RISK = {"Rendah": "#2F9E6E", "Sedang": "#E8A317", "Tinggi": "#D64545"}
RISK_BG = {"light": {"Rendah": "#DDF3E8", "Sedang": "#FDF0CF", "Tinggi": "#FBE0E0"},
           "dark": {"Rendah": "#12382B", "Sedang": "#3A2F10", "Tinggi": "#431B1E"}}
RISK_FG = {"light": {"Rendah": "#146B45", "Sedang": "#7A5A06", "Tinggi": "#8F2323"},
           "dark": {"Rendah": "#6EE0AB", "Sedang": "#F2C46B", "Tinggi": "#FF8A8A"}}


def pal():
    try:
        t = st.context.theme.type
    except Exception:
        t = "light"
    return DARK if t == "dark" else LIGHT


def inject_css():
    p = pal()
    btn_fg = "#FFFFFF" if p["mode"] == "light" else "#06222C"
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, .stApp, .stApp p, .stApp span, .stApp label, .stApp div, .stApp button, .stApp input, .stApp textarea {{
  font-family:Inter,"Segoe UI",system-ui,sans-serif; }}
[data-testid="stIconMaterial"], .material-symbols-rounded, [class*="material-symbols"] {{
  font-family:"Material Symbols Rounded" !important; }}
.stApp {{ background:{p['bg']}; color:{p['ink']}; }}
.block-container {{ padding:5.6rem 24px 2.5rem 24px !important; max-width:100% !important; }}
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] {{ gap:16px; }}
[data-testid="stHorizontalBlock"] {{ gap:16px; align-items:stretch; }}
header[data-testid="stHeader"] {{
  background:linear-gradient(90deg,{p['bar_from']},{p['bar_to']}); height:60px; margin:14px 24px 0 24px;
  width:calc(100% - 48px); border-radius:14px; border:1px solid {p['border']}; box-shadow:{p['shadow']}; }}
header[data-testid="stHeader"] * {{ color:#E6F3F7 !important; }}
header[data-testid="stHeader"] [data-testid="stHeaderLogo"], header[data-testid="stHeader"] img {{ height:30px; margin-right:18px; }}
header[data-testid="stHeader"] [data-testid="stTopNavLink"] {{ padding:7px 14px; border-radius:8px; }}
header[data-testid="stHeader"] a[aria-current="page"], header[data-testid="stHeader"] [data-testid="stTopNavLink"][aria-current="page"] {{
  background:{'#FFFFFF' if p['mode']=='light' else '#3CC4DE'} !important; border-radius:8px; box-shadow:0 2px 10px rgba(60,196,222,0.35); }}
header[data-testid="stHeader"] a[aria-current="page"] *, header[data-testid="stHeader"] [data-testid="stTopNavLink"][aria-current="page"] * {{
  color:{'#0B5568' if p['mode']=='light' else '#06222C'} !important; font-weight:700; }}
[data-testid="stSidebar"], [data-testid="collapsedControl"] {{ display:none; }}
[data-testid="stAppDeployButton"], .stDeployButton {{ display:none !important; }}
h1,h2,h3,h4 {{ color:{p['ink']}; letter-spacing:-0.01em; }}

/* kartu: gradasi, padding lega, tinggi sama dalam satu baris */
[class*="st-key-card"] {{
  background:linear-gradient(165deg,{p['card_from']} 0,{p['card_to']} 65%); border:1px solid {p['border']};
  border-radius:16px; box-shadow:{p['shadow']}; padding:20px 24px !important; gap:10px !important; box-sizing:border-box; }}
[class*="st-key-ai"] {{ background:{p['ai_bg']}; border:1px solid {p['info_bd']}; border-radius:16px; padding:20px 24px !important; gap:10px !important; box-sizing:border-box; }}
[class*="st-key-card"] > *, [class*="st-key-ai"] > * {{ flex-shrink:0; }}
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] {{ height:100%; }}
[data-testid="stLayoutWrapper"]:has(> [class*="st-key-"][class*="grow"]) {{ flex:1 1 auto; display:flex; flex-direction:column; }}
[class*="st-key-card"], [class*="st-key-ai"] {{ flex:0 0 auto !important; height:auto; }}
[class*="st-key-"][class*="grow"] {{ flex:1 1 auto !important; height:100%; }}
[data-testid="stColumn"] [data-testid="stElementContainer"] {{ width:100%; }}
.st-key-card_grow_mini [data-testid="stElementContainer"]:has(iframe) {{ flex:1 1 auto; min-height:260px; }}
.st-key-card_grow_mini iframe {{ height:100% !important; min-height:260px; border-radius:10px; }}

.fs-lbl {{ font-size:13px; color:{p['sub']}; display:flex; align-items:center; gap:8px; line-height:20px; }}
.fs-big {{ font-size:32px; font-weight:700; line-height:40px; color:{p['ink']}; }}
.fs-mid {{ font-size:22px; font-weight:700; line-height:30px; color:{p['ink']}; }}
.fs-title + div {{ margin-top:6px; }}
.fs-sub {{ font-size:12px; line-height:18px; color:{p['sub']}; }}
.fs-title {{ font-size:15px; font-weight:600; line-height:22px; color:{p['ink']}; }}
.fs-info {{ background:{p['info_bg']}; border:1px solid {p['info_bd']}; border-radius:12px; padding:10px 18px;
  display:flex; align-items:center; gap:10px; font-size:13px; color:{p['ink']}; }}
.fs-pill {{ margin-left:auto; padding:3px 10px; border-radius:999px; background:{p['chip']}; font-size:12px; font-weight:600; white-space:nowrap; }}
.fs-warn {{ display:inline-flex; align-items:center; gap:8px; padding:6px 12px; border-radius:10px; background:{p['warn_bg']};
  border:1px solid {p['warn_bd']}; font-size:13px; font-weight:600; color:{p['warn_ink']}; }}
.fs-row {{ display:flex; align-items:center; gap:12px; font-size:13px; margin:10px 0; color:{p['ink']}; }}
.fs-row .n {{ width:140px; flex-shrink:0; line-height:18px; }}
.fs-row .t {{ flex:1; height:12px; border-radius:6px; background:{p['track']}; }}
.fs-row .t > div {{ height:12px; border-radius:6px; }}
.fs-row .v {{ width:52px; text-align:right; font-variant-numeric:tabular-nums; }}
.fs-badge {{ display:inline-block; padding:4px 18px; border-radius:999px; font-size:22px; font-weight:700; }}
.fs-rec {{ display:flex; align-items:flex-start; gap:14px; }}
.fs-ico {{ width:40px; height:40px; border-radius:12px; background:{p['chip']}; display:flex; align-items:center; justify-content:center; flex-shrink:0; }}
.fs-note {{ font-size:11px; line-height:16px; color:{p['sub']}; }}
.fs-cat {{ background:{p['chip']}; border-radius:12px; padding:12px 16px; }}
div.stButton > button, div.stDownloadButton > button {{ white-space:nowrap; min-height:44px; padding:0 18px; }}
div.stButton > button[kind="primary"], div.stDownloadButton > button[kind="primary"] {{
  background:{p['accent']}; color:{btn_fg}; border:0; border-radius:10px; font-weight:600; }}
div.stButton > button[kind="primary"] * {{ color:{btn_fg} !important; }}
div.stButton > button[kind="secondary"], div.stDownloadButton > button {{
  border-radius:10px; border:1px solid {p['info_bd']}; background:transparent; color:{p['accent']}; font-weight:600; }}
.stSelectbox label, .stDateInput label, .stSlider label, .stCheckbox label {{ color:{p['sub']} !important; font-size:13px; }}
[data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"]) {{ margin:0; }}
[data-testid="stMarkdownContainer"] {{ margin-bottom:0 !important; }}
[data-testid="stMarkdownContainer"] p {{ margin:0; }}
</style>""", unsafe_allow_html=True)


def icon(name, size=18):
    p = pal()
    c = p["accent"]
    paths = {
        "house": '<path d="M4 11 12 4l8 7M6 10v6M18 10v6M3 19c2-1.5 4-1.5 6 0s4 1.5 6 0 4-1.5 6 0"/>',
        "shield": '<path d="M12 3 5 6v5c0 4.5 3 8 7 10 4-2 7-5.5 7-10V6l-7-3z"/>',
        "pin": '<path d="M12 21s-6-5.5-6-10a6 6 0 1 1 12 0c0 4.5-6 10-6 10z"/><circle cx="12" cy="11" r="2"/>',
        "people": '<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6M16 6a3 3 0 0 1 0 6M18 14c1.7.7 3 2.5 3 5"/>',
        "route": '<path d="M4 12h12M12 6l6 6-6 6M4 20V4"/>',
        "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
        "warn": '<path d="M12 4 3 20h18L12 4zM12 10v4M12 17h.01"/>',
    }
    col = "#B7791F" if name == "warn" and p["mode"] == "light" else ("#F2C46B" if name == "warn" else c)
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{col}" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths[name]}</svg>')


def bars(rows, color=None, fmt="{:.0f}%", colors=None):
    """Batang horizontal HTML. rows = [(label, nilai_0_100, teks_nilai)]."""
    p = pal()
    out = []
    for i, (lab, pct, txt) in enumerate(rows):
        col = (colors[i] if colors else None) or color or p["accent"]
        out.append(f'<div class="fs-row"><span class="n">{lab}</span><div class="t"><div style="width:{max(2,min(100,pct)):.0f}%;background:{col}"></div></div><span class="v">{txt}</span></div>')
    return "".join(out)


def badge(kategori):
    p = pal()
    m = p["mode"]
    return f'<span class="fs-badge" style="background:{RISK_BG[m][kategori]};color:{RISK_FG[m][kategori]}">{kategori}</span>'