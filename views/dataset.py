"""About the dataset: source, data dictionary, cleaning steps and charts.
Raw records are tucked away in a preview at the bottom of the page."""
import json

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import config, ui
from src.data_prep import load_raw
from views.common import get_clean_data


def render():
    ui.page_header("Data & model", "About the dataset",
                   "Where the training data comes from, what it contains and how it was prepared.")
    raw, df = load_raw(), get_clean_data()
    cleaning = json.loads(config.CLEANING_REPORT.read_text()) if config.CLEANING_REPORT.exists() else None
    zeros = {c: int((raw[c] == 0).sum()) for c in config.ZERO_MEANS_MISSING}
    pos = int(raw[config.TARGET].sum())

    ui.kpis([("Records", f"{len(raw):,}", "one row per person"),
             ("Measurements", len(raw.columns) - 1, "plus 1 target column"),
             ("Diabetes cases", f"{pos} ({pos / len(raw):.0%})", f"{len(raw) - pos} without diabetes"),
             ("Values not recorded", sum(zeros.values()), "stored as 0 — fixed in cleaning")])

    a, b = st.columns([1.6, 1], gap="medium")
    with a:
        with ui.card("card_d_source", "Source"):
            ui.facts([("Dataset", "Pima Indians Diabetes Database"),
                      ("Original owner", "National Institute of Diabetes and Digestive and Kidney Diseases (NIDDK), USA"),
                      ("People", "Women aged 21+ of Pima Indian heritage, near Phoenix, Arizona"),
                      ("Target", "<code>Outcome</code> — tested positive for diabetes (WHO criteria)"),
                      ("Reference", "Smith et al. (1988), <i>Using the ADAP learning algorithm to forecast the onset "
                                    "of diabetes mellitus</i>, Proc. SCAMC, pp. 261–265"),
                      ("Public copy", "UCI Machine Learning Repository / Kaggle")])
    with b:
        with ui.card("card_d_balance", "Class balance", "Models use class weights to handle this"):
            fig = go.Figure(go.Pie(labels=["No diabetes", "Diabetes"], values=[len(raw) - pos, pos], hole=.62,
                                   marker_colors=[ui.GREEN, ui.RED], sort=False, textinfo="percent"))
            ui.show(ui.style(fig, 235, legend=True), "ds_balance")

    st.write("")
    with ui.card("card_d_dict", "Data dictionary", "What each column means and which model uses it"):
        dictionary = pd.DataFrame([{
            "Column": c, "Meaning": d, "Unit": u, "Valid range": r,
            "Not recorded": zeros.get(c, 0),
            "Quick model": c in config.FEATURES_SCREENING, "Detailed model": c in config.FEATURES_DETAILED,
        } for c, (d, u, r) in config.COLUMNS.items()])
        st.dataframe(dictionary, hide_index=True, width="stretch",
                     column_config={"Column": st.column_config.TextColumn(width="medium"),
                                    "Meaning": st.column_config.TextColumn(width="large"),
                                    "Quick model": st.column_config.CheckboxColumn(),
                                    "Detailed model": st.column_config.CheckboxColumn()})

    st.write("")
    with ui.card("card_d_prep", "How the data was prepared", "Pipeline steps 1 and 2"):
        tr = cleaning["train_rows"] if cleaning else 614
        te = cleaning["test_rows"] if cleaning else 154
        ui.steps([("Load raw file", f"{len(raw)} rows × {len(raw.columns)} columns, no blank cells, no duplicates."),
                  ("Mark impossible zeros", f"{sum(zeros.values())} zeros in 5 columns set to missing (NaN)."),
                  ("Split 80 / 20", f"{tr} training rows and {te} test rows, same diabetes share in both."),
                  ("Fill missing values", "Median of the training set — learned inside the model pipeline."),
                  ("Scale features", "StandardScaler so every feature has mean 0 and standard deviation 1.")])

    st.write("")
    with ui.card("card_d_explore", "Explore the data"):
        t1, t2, t3 = st.tabs(["Distribution by outcome", "Link with diabetes", "Values not recorded"])
        labelled = df.assign(Group=df[config.TARGET].map({0: "No diabetes", 1: "Diabetes"}))
        cmap = {"No diabetes": ui.GREEN, "Diabetes": ui.RED}
        with t1:
            col = st.selectbox("Feature", config.FEATURES_DETAILED, index=1,
                               format_func=lambda c: config.NICE_NAMES[c])
            c1, c2 = st.columns([1.6, 1])
            fig = px.histogram(labelled, x=col, color="Group", barmode="overlay", opacity=.65, nbins=30,
                               color_discrete_map=cmap)
            fig.update_xaxes(title=f"{config.NICE_NAMES[col]} ({config.COLUMNS[col][1]})")
            fig.update_yaxes(title="People")
            with c1:
                ui.show(ui.style(fig, 300, legend=True), "ds_hist")
            fig = px.box(labelled, x="Group", y=col, color="Group", color_discrete_map=cmap)
            fig.update_xaxes(title="")
            fig.update_yaxes(title="")
            with c2:
                ui.show(ui.style(fig, 300), "ds_box")
            med = labelled.groupby("Group")[col].median()
            st.caption(f"Median {config.NICE_NAMES[col].lower()}: {med['No diabetes']:g} without diabetes vs "
                       f"{med['Diabetes']:g} with diabetes. Missing values are left out of these charts.")
        with t2:
            corr = df.corr()[config.TARGET].drop(config.TARGET).sort_values()
            fig = go.Figure(go.Bar(x=corr.values, y=[config.NICE_NAMES[c] for c in corr.index], orientation="h",
                                   marker_color=ui.PRIMARY, text=[f"{v:.2f}" for v in corr.values],
                                   textposition="outside", cliponaxis=False))
            fig.update_xaxes(title="Correlation with diabetes (Pearson r)", range=[0, max(corr.max() * 1.2, .1)])
            ui.show(ui.style(fig, 320), "ds_corr")
            st.caption(f"Glucose has the strongest link (r = {corr['Glucose']:.2f}). That is why the detailed model, "
                       "which uses lab values, is more accurate than quick screening.")
        with t3:
            z = pd.Series(zeros).sort_values()
            fig = go.Figure(go.Bar(x=z.values / len(raw) * 100, y=[config.NICE_NAMES[c] for c in z.index],
                                   orientation="h", marker_color=ui.AMBER,
                                   text=[f"{v} rows" for v in z.values], textposition="outside", cliponaxis=False))
            fig.update_xaxes(title="Share of rows not recorded (%)", range=[0, 60])
            ui.show(ui.style(fig, 280), "ds_missing")
            st.caption("Insulin and skin thickness are missing for many people, so they carry less weight "
                       "in the model. They are not used in quick screening at all.")

    st.write("")
    with st.expander("Preview records and download the data"):
        st.caption("First 10 rows of the cleaned dataset. Empty cells were stored as 0 in the original file.")
        st.dataframe(df.head(10), hide_index=True, width="stretch")
        c1, c2, _ = st.columns([1, 1, 2])
        c1.download_button("Original file (CSV)", config.RAW_DATA.read_bytes(), file_name="diabetes_raw.csv",
                           mime="text/csv", width="stretch")
        c2.download_button("Cleaned file (CSV)", df.to_csv(index=False), file_name="diabetes_clean.csv",
                           mime="text/csv", width="stretch")
    st.write("")
    ui.note("<b>Limitations.</b> The data contains only women from one community, aged 21–81, collected in the USA. "
            "Results for men, younger people or other populations should be treated with extra caution.", "info")
    ui.footer()
