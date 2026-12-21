"""DiaScreen - AI-based early diabetes risk screening.

Run the pipeline once (python pipeline/run_all.py), then:  streamlit run app.py
"""
import streamlit as st

from src import auth, config, ui
from src.predict import models_ready

st.set_page_config(page_title="DiaScreen · Diabetes Risk Screening", page_icon=str(config.LOGO), layout="wide")
ui.apply_style()
auth.init_db()

# ---- the models must exist first (created by the pipeline)
if not models_ready():
    ui.page_header("Setup", "Models not found", "Run the training pipeline once, then refresh this page.")
    st.code("python pipeline/run_all.py", language="bash")
    st.stop()

from views import (about, assessment, batch, common, dashboard, dataset, guide,  # noqa: E402
                   history, login, performance, whatif)

# ---- sign-in screen
if "user" not in st.session_state:
    login.render()
    st.stop()

# ---- navigation, grouped into sections
P = {
    "dashboard": st.Page(dashboard.render, title="Dashboard", icon=":material/space_dashboard:",
                         url_path="dashboard", default=True),
    "assessment": st.Page(assessment.render, title="New assessment", icon=":material/stethoscope:", url_path="assessment"),
    "whatif": st.Page(whatif.render, title="What-if simulator", icon=":material/tune:", url_path="what-if"),
    "batch": st.Page(batch.render, title="Batch screening", icon=":material/groups:", url_path="batch"),
    "history": st.Page(history.render, title="My history", icon=":material/history:", url_path="history"),
    "dataset": st.Page(dataset.render, title="About the dataset", icon=":material/dataset:", url_path="dataset"),
    "performance": st.Page(performance.render, title="Model performance", icon=":material/insights:",
                           url_path="model"),
    "guide": st.Page(guide.render, title="Health guide", icon=":material/menu_book:", url_path="guide"),
    "about": st.Page(about.render, title="About the project", icon=":material/info:", url_path="about"),
}
common.PAGES.update(P)

st.logo(str(config.ROOT / "assets" / "brand.png"), size="large")
nav = st.navigation({
    "Overview": [P["dashboard"]],
    "Screening": [P["assessment"], P["whatif"], P["batch"]],
    "Records": [P["history"]],
    "Data & model": [P["dataset"], P["performance"]],
    "Help": [P["guide"], P["about"]],
})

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
