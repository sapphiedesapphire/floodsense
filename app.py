import streamlit as st

st.set_page_config(page_title="FloodSense", page_icon=":material/flood:", layout="wide",
                   initial_sidebar_state="collapsed")

from core.theme import inject_css

inject_css()
from core.theme import pal
import os
_L = os.path.join(os.path.dirname(__file__), "assets", f"logo_{pal()['mode']}.svg")
st.logo(_L, icon_image=_L, size="large")

pages = [
    st.Page("views/dashboard.py", title="Dashboard", icon=":material/dashboard:", default=True),
    st.Page("views/estimasi.py", title="Estimasi", icon=":material/water_damage:"),
    st.Page("views/model.py", title="Tentang Model", icon=":material/info:"),
]
nav = st.navigation(pages, position="top")
nav.run()