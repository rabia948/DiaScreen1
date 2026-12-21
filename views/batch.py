"""Batch screening: upload a CSV and screen many people at once."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import config, ui
from src.predict import batch_predict
from views.common import get_models

ORDER = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}


def render():
    ui.page_header("Screening", "Batch screening",
                   "Screen a group — for example a health camp or clinic list — from one CSV file.")
    a, b = st.columns([1, 1.6], gap="medium")
    with a:
        with ui.card("card_b_template", "1 · Download the template"):
            st.markdown("Required columns: **Age, BloodPressure, Pregnancies, FamilyHistory** "
                        "(None / Some / Strong) and either **BMI** or **Height_cm + Weight_kg**.")
            st.markdown("Optional: **Name**, and **Glucose / Insulin / SkinThickness** — rows with a glucose "
                        "value use the detailed model.")
            st.download_button("Download CSV template", config.BATCH_TEMPLATE.read_bytes(),
                               file_name="batch_template.csv", mime="text/csv", width="stretch",
                               icon=":material/download:")
    with b:
        with ui.card("card_b_upload", "2 · Upload your file"):
            up = st.file_uploader("CSV file (max 5,000 rows)", type=["csv"], label_visibility="collapsed")
            st.caption("Results are not saved to your personal history.")

    if up is None:
        ui.footer()
        return
    try:
        raw = pd.read_csv(up, keep_default_na=False, na_values=[""])  # keep the word "None" as text
    except Exception as e:
        st.error(f"Could not read this file: {e}")
        return
    if len(raw) > 5000:
        st.error("Please upload at most 5,000 rows at a time.")
        return
    models, _ = get_models()
    res, problems = batch_predict(models, raw)
    if res is None or res.empty:
        st.error("No rows could be screened.")
        for p in problems[:10]:
            st.caption(p)
        return

    st.write("")
    ui.kpis([("People screened", len(res), f"{len(problems)} row(s) skipped" if problems else "no rows skipped"),
             ("High risk", int((res["Level"] == "HIGH").sum()), "refer for a blood test soon"),
             ("Medium risk", int((res["Level"] == "MEDIUM").sum()), "test within a few weeks"),
             ("Low risk", int((res["Level"] == "LOW").sum()), "routine check")])
    shown = res.sort_values(["Level", "Risk %"], key=lambda c: c.map(ORDER) if c.name == "Level" else -c)
    left, right = st.columns([1, 2], gap="medium")
    with left:
        with ui.card("card_b_pie", "Risk levels"):
            counts = res["Level"].value_counts().reindex(["LOW", "MEDIUM", "HIGH"]).fillna(0)
            fig = go.Figure(go.Pie(labels=[l.title() for l in counts.index], values=counts.values, hole=.62,
                                   marker_colors=[ui.GREEN, ui.AMBER, ui.RED], sort=False, textinfo="value"))
            ui.show(ui.style(fig, 280, legend=True), "batch_pie")
    with right:
        with ui.card("card_b_table", "3 · Results", "Sorted with the highest risk first"):
            st.dataframe(shown, hide_index=True, width="stretch",
                         column_config={"Risk %": st.column_config.ProgressColumn("Risk", format="%.0f%%",
                                                                                   min_value=0, max_value=100)})
            st.download_button("Download results (CSV)", shown.to_csv(index=False), file_name="batch_results.csv",
                               mime="text/csv", type="primary", icon=":material/download:")
    if problems:
        with st.expander(f"{len(problems)} row(s) skipped"):
            for p in problems[:50]:
                st.write("- " + p)
    st.write("")
    ui.disclaimer()
    ui.footer()
