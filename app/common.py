"""Shared helpers for the dashboard pages. All numbers come from scripts/analysis.py."""
import sys
from pathlib import Path

import matplotlib
import streamlit as st

matplotlib.use("Agg")  # draw charts without opening windows

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import analysis as a  # noqa: E402


@st.cache_data
def cached(name, *args, **kwargs):
    """Call analysis.<name>(...) once and reuse the result."""
    return getattr(a, name)(*args, **kwargs)


def rs(x):
    return "—" if x is None else f"Rs {x:,.0f}"


def source_note(text):
    st.caption(f"Source: {text}")
