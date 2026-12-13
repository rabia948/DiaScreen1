"""Model performance on the unseen test set."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import config, ui
from views.common import get_models

METRICS = ["Accuracy", "Precision", "Recall", "F1-score", "ROC-AUC"]


def render():
    _, ev = get_models()
    ui.page_header("Model performance", f"Test set · {ev['screening']['test_rows']} people")
    choice = st.segmented_control("Model", ["Quick screening", "Detailed"], default="Quick screening",
                                  label_visibility="collapsed")
    mode = "detailed" if choice == "Detailed" else "screening"
    e, m = ev[mode], ev[mode]["metrics"]

    ui.kpis([("Model", e["best"], ""), ("Recall", f"{m['Recall']:.0%}", ""),
             ("Precision", f"{m['Precision']:.0%}", ""), ("ROC-AUC", f"{m['ROC-AUC']:.2f}", "")])

    with ui.card("card_p_compare", "Algorithms compared"):
        table = pd.DataFrame(e["comparison"]).T[METRICS]
        table.insert(0, "Selected", [n == e["best"] for n in table.index])
        st.dataframe(table.reset_index(names="Algorithm"), hide_index=True, width="stretch",
                     column_config={"Selected": st.column_config.CheckboxColumn(width="small"),
                                    **{k: st.column_config.NumberColumn(format="%.3f") for k in METRICS}})

    st.write("")
    a, b, c = st.columns(3, gap="medium")
    with a:
        with ui.card("card_p_cm", "Confusion matrix"):
            cm = e["confusion_matrix"]
            labels = ["No", "Yes"]
            fig = go.Figure(go.Heatmap(z=cm, x=labels, y=labels, colorscale=[[0, "#EFF6FF"], [1, "#0F6CBD"]],
                                       showscale=False, text=cm, texttemplate="%{text}", textfont={"size": 20}))
            fig.update_xaxes(title="Predicted")
            fig.update_yaxes(title="Actual", autorange="reversed")
            ui.show(ui.style(fig, 260), "perf_cm")
    with b:
        with ui.card("card_p_imp", "Feature importance"):
            imp = pd.Series(e["importance"]).sort_values()
            fig = go.Figure(go.Bar(x=imp.values, y=[config.NICE_NAMES[k] for k in imp.index], orientation="h",
                                   marker_color=ui.PRIMARY))
            ui.show(ui.style(fig, 260), "perf_imp")
    with c:
        with ui.card("card_p_roc", "ROC curve"):
            fig = go.Figure()
            fig.add_scatter(x=e["roc"]["fpr"], y=e["roc"]["tpr"], mode="lines", line=dict(color=ui.PRIMARY, width=2.5))
            fig.add_scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(color="#94A3B8", dash="dash"))
            fig.update_xaxes(title="False positive rate")
            fig.update_yaxes(title="True positive rate")
            ui.show(ui.style(fig, 260), "perf_roc")
