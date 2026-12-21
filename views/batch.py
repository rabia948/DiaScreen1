"""Batch screening: upload a CSV and screen many people at once."""
import pandas as pd
import streamlit as st

from src import config, ui
from src.predict import batch_predict
from views.common import get_models

ORDER = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}


def render():
    ui.page_header("Batch screening")
    with ui.card("card_b_upload"):
        up = st.file_uploader("Upload a CSV file", type=["csv"])
        st.download_button("Download template", config.BATCH_TEMPLATE.read_bytes(), file_name="batch_template.csv",
                           mime="text/csv", icon=":material/download:")
    if up is None:
        return
    try:
        raw = pd.read_csv(up, keep_default_na=False, na_values=[""])  # keep the word "None" as text
    except Exception as e:
        st.error(f"Could not read this file: {e}")
        return
    if len(raw) > 5000:
        st.error("Please upload at most 5,000 rows.")
        return
    models, _ = get_models()
    res, problems = batch_predict(models, raw)
    if res is None or res.empty:
        st.error("No rows could be screened. " + (problems[0] if problems else ""))
        return

    st.write("")
    ui.kpis([("Screened", len(res), f"{len(problems)} skipped" if problems else ""),
             ("High risk", int((res["Level"] == "HIGH").sum()), ""),
             ("Medium risk", int((res["Level"] == "MEDIUM").sum()), ""),
             ("Low risk", int((res["Level"] == "LOW").sum()), "")])
    shown = res.sort_values(["Level", "Risk %"], key=lambda c: c.map(ORDER) if c.name == "Level" else -c)
    with ui.card("card_b_table", "Results"):
        st.dataframe(shown, hide_index=True, width="stretch",
                     column_config={"Risk %": st.column_config.ProgressColumn("Risk", format="%.0f%%",
                                                                               min_value=0, max_value=100)})
        st.download_button("Download results", shown.to_csv(index=False), file_name="batch_results.csv",
                           mime="text/csv", type="primary", icon=":material/download:")
    if problems:
        with st.expander(f"{len(problems)} row(s) skipped"):
            for p in problems[:50]:
                st.write("- " + p)
