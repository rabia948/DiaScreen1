"""DiaScreen - AI-based early diabetes risk screening.

Run the pipeline once (python pipeline/run_all.py), then:  streamlit run app.py
If the models are missing (e.g. a fresh deployment on Streamlit Community Cloud), the app
runs the pipeline itself on first start.
"""
import subprocess
import sys

import streamlit as st

from src import auth, config, ui
from src.predict import models_ready

st.set_page_config(page_title="DiaScreen · Diabetes Risk Screening", page_icon=str(config.LOGO), layout="wide")
ui.apply_style()
auth.init_db()

# ---- the models must exist first (created by the pipeline)
@st.cache_resource(show_spinner=False)
def train_models():
    """Run pipeline/run_all.py once per server. Streamlit makes other visitors wait for it."""
    return subprocess.run([sys.executable, str(config.ROOT / "pipeline" / "run_all.py")],
                          cwd=config.ROOT, capture_output=True, text=True)


if not models_ready():
    ui.page_header("Setting up DiaScreen", "First start: training the models on the dataset. "
                                         "This takes about one to two minutes and happens only once.")
    with st.spinner("Training and evaluating the models…"):
        result = train_models()
    if result.returncode == 0 and models_ready():
        st.rerun()
    train_models.clear()
    st.error("Training failed. Run `python pipeline/run_all.py` in the project folder to see the details.")
    st.code((result.stdout + result.stderr)[-3000:])
    st.stop()

from views import (assessment, batch, common, dashboard, dataset, history, login,  # noqa: E402
                   performance, whatif)

# ---- sign-in screen
if "user" not in st.session_state:
    login.render()
    st.stop()

# ---- navigation
P = {
    "dashboard": st.Page(dashboard.render, title="Dashboard", icon=":material/space_dashboard:",
                         url_path="dashboard", default=True),
    "assessment": st.Page(assessment.render, title="New assessment", icon=":material/stethoscope:", url_path="assessment"),
    "whatif": st.Page(whatif.render, title="What-if simulator", icon=":material/tune:", url_path="what-if"),
    "batch": st.Page(batch.render, title="Batch screening", icon=":material/groups:", url_path="batch"),
    "history": st.Page(history.render, title="My history", icon=":material/history:", url_path="history"),
    "dataset": st.Page(dataset.render, title="Dataset", icon=":material/dataset:", url_path="dataset"),
    "performance": st.Page(performance.render, title="Model performance", icon=":material/insights:",
                           url_path="model"),
}
common.PAGES.update(P)

st.logo(str(config.ROOT / "assets" / "brand.png"), size="large", icon_image=str(config.LOGO))
nav = st.navigation(list(P.values()))

with st.sidebar:
    u = st.session_state.user
    initials = "".join(w[0] for w in u["full_name"].split()[:2]).upper()
    st.markdown(f'<div class="user-box"><div class="avatar">{initials}</div>'
                f'<div><b>{u["full_name"]}</b><span>@{u["username"]}</span></div></div>', unsafe_allow_html=True)
    if st.button("Sign out", icon=":material/logout:", width="stretch"):
        for k in ["user", "last_result"]:
            st.session_state.pop(k, None)
        st.rerun()

nav.run()
