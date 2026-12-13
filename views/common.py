"""Things several pages need: cached models and data, the current user and page links."""
import streamlit as st

from src import config
from src.data_prep import load_clean
from src.predict import load_models

PAGES = {}  # filled by app.py: name -> st.Page, used for links between pages


@st.cache_resource
def get_models():
    return load_models()


@st.cache_data
def get_clean_data():
    return load_clean()


def user():
    return st.session_state["user"]


def link(name, label, icon=None):
    st.page_link(PAGES[name], label=label, icon=icon, width="stretch")


MODE_LABEL = {m: v["long"] for m, v in config.MODES.items()}
