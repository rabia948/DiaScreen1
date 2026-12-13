"""The dataset behind the models."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import config, ui
from src.data_prep import load_raw
from views.common import get_clean_data


def render():
    ui.page_header("Dataset", "Pima Indians Diabetes Database · NIDDK, USA")
    raw, df = load_raw(), get_clean_data()
    zeros = {c: int((raw[c] == 0).sum()) for c in config.ZERO_MEANS_MISSING}
    pos = int(raw[config.TARGET].sum())

    ui.kpis([("Records", f"{len(raw):,}", ""),
             ("Features", len(raw.columns) - 1, ""),
             ("Diabetes cases", f"{pos / len(raw):.0%}", f"{pos} of {len(raw)}"),
             ("Missing values", sum(zeros.values()), "recorded as 0")])

    with ui.card("card_d_dict", "Columns"):
        dictionary = pd.DataFrame([{
            "Column": c, "Meaning": d, "Unit": u, "Range": r, "Missing": zeros.get(c, 0),
            "Quick model": c in config.FEATURES_SCREENING, "Detailed model": c in config.FEATURES_DETAILED,
        } for c, (d, u, r) in config.COLUMNS.items()])
        st.dataframe(dictionary, hide_index=True, width="stretch",
                     column_config={"Column": st.column_config.TextColumn(width="medium"),
                                    "Quick model": st.column_config.CheckboxColumn(width="small"),
                                    "Detailed model": st.column_config.CheckboxColumn(width="small")})

    st.write("")
    with ui.card("card_d_explore", "Charts"):
        t1, t2, t3 = st.tabs(["Distribution", "Correlation with diabetes", "Class balance"])
        labelled = df.assign(Group=df[config.TARGET].map({0: "No diabetes", 1: "Diabetes"}))
        cmap = {"No diabetes": ui.GREEN, "Diabetes": ui.RED}
        with t1:
            col = st.selectbox("Feature", config.FEATURES_DETAILED, index=1,
                               format_func=lambda c: config.NICE_NAMES[c], label_visibility="collapsed")
            fig = px.histogram(labelled, x=col, color="Group", barmode="overlay", opacity=.65, nbins=30,
                               color_discrete_map=cmap)
            fig.update_xaxes(title=f"{config.NICE_NAMES[col]} ({config.COLUMNS[col][1]})")
            fig.update_yaxes(title="People")
            ui.show(ui.style(fig, 300, legend=True), "ds_hist")
        with t2:
            corr = df.corr()[config.TARGET].drop(config.TARGET).sort_values()
            fig = go.Figure(go.Bar(x=corr.values, y=[config.NICE_NAMES[c] for c in corr.index], orientation="h",
                                   marker_color=ui.PRIMARY, text=[f"{v:.2f}" for v in corr.values],
                                   textposition="outside", cliponaxis=False))
            fig.update_xaxes(title="Pearson r", range=[0, max(corr.max() * 1.2, .1)])
            ui.show(ui.style(fig, 300), "ds_corr")
        with t3:
            fig = go.Figure(go.Pie(labels=["No diabetes", "Diabetes"], values=[len(raw) - pos, pos], hole=.62,
                                   marker_colors=[ui.GREEN, ui.RED], sort=False, textinfo="percent+value"))
            ui.show(ui.style(fig, 300, legend=True), "ds_balance")

    st.write("")
    with st.expander("View records"):
        st.dataframe(df.head(50), hide_index=True, width="stretch", height=300)
        c1, c2, _ = st.columns([1, 1, 2])
        c1.download_button("Original CSV", config.RAW_DATA.read_bytes(), file_name="diabetes_raw.csv",
                           mime="text/csv", width="stretch")
        c2.download_button("Cleaned CSV", df.to_csv(index=False), file_name="diabetes_clean.csv",
                           mime="text/csv", width="stretch")
