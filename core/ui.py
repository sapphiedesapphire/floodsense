import plotly.graph_objects as go
import streamlit as st
from core.theme import pal


def style_fig(fig, h=190):
    p = pal()
    fig.update_layout(template=p["plotly"], height=h, margin=dict(l=4, r=4, t=4, b=4),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color=p["ink"], size=12), showlegend=False)
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor=p["border"], zeroline=False)
    return fig


ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/{}/MapServer/tile/{{z}}/{{y}}/{{x}}"


def peta_dasar(lat=-6.9, lon=107.6, zoom=8, height=470, kontrol=False):
    """Peta Leaflet dengan basemap Esri. Terang: Street Map (sama seperti di notebook). Gelap: Dark Gray.
    kontrol=True menambah tombol layer (Topografi, Satelit). Jangan dipakai bersama HeatMap:
    kombinasi LayerControl + HeatMap membuat streamlit-folium gagal merender peta (iframe tinggi 0)."""
    import folium
    p = pal()
    m = folium.Map(location=[lat, lon], zoom_start=zoom, tiles=None, control_scale=True, zoom_control=True)
    layers = [
        ("Peta jalan", "World_Street_Map", p["mode"] == "light"),
        ("Peta gelap", "Canvas/World_Dark_Gray_Base", p["mode"] == "dark"),
        ("Topografi", "World_Topo_Map", False),
        ("Satelit", "World_Imagery", False),
    ]
    for nama, path, tampil in layers:
        if not kontrol and not tampil:
            continue
        folium.TileLayer(tiles=ESRI.format(path), attr="Esri", name=nama, max_zoom=18, overlay=False, control=kontrol, show=tampil).add_to(m)
    if kontrol:
        folium.LayerControl(position="topright", collapsed=True).add_to(m)
    return m


def tampil_peta(m, height=470, key=None):
    from streamlit_folium import st_folium
    return st_folium(m, height=height, use_container_width=True, returned_objects=[], key=key)