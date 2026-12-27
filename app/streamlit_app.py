"""Crop Choice and Profit Risk in Toba Tek Singh — dashboard.

Run from the project folder:
    streamlit run app/streamlit_app.py
"""
import sys
from pathlib import Path

import streamlit as st

# Let the pages in views/ import common.py, however the app is started.
APP_DIR = str(Path(__file__).resolve().parent)
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

st.set_page_config(page_title="Crop Choice — Toba Tek Singh", page_icon="🌾", layout="wide")

pages = [
    st.Page("views/overview.py", title="Overview", icon="🏠", default=True),
    st.Page("views/calculator.py", title="Profit calculator", icon="🧮"),
    st.Page("views/trends.py", title="Crop trends", icon="📈"),
    st.Page("views/prices.py", title="Prices and costs", icon="💰"),
    st.Page("views/about.py", title="Data and methods", icon="📄"),
]
st.navigation(pages).run()
