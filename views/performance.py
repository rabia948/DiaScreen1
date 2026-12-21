"""Model performance: how the models were chosen and how well they do on unseen data."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import config, ui
from views.common import get_models

METRICS = ["Accuracy", "Precision", "Recall", "F1-score", "ROC-AUC"]


def render():
    _, ev = get_models()
    ui.page_header("Data & model", "Model performance",
                   f"Three algorithms were tuned and compared. Scores below come from "
                   f"{ev['screening']['test_rows']} test people the models never saw during training.")
    choice = st.segmented_control("Model", ["Quick screening", "Detailed"], default="Quick screening",
                                  label_visibility="collapsed")
    mode = "detailed" if choice == "Detailed" else "screening"
    e = ev[mode]
    m = e["metrics"]

    ui.kpis([("Selected model", e["best"], f"{len(e['features'])} input features"),
             ("Recall", f"{m['Recall']:.0%}", "diabetes cases correctly flagged"),
             ("Precision", f"{m['Precision']:.0%}", "flagged people who really had diabetes"),
             ("ROC-AUC", f"{m['ROC-AUC']:.2f}", "1.0 = perfect, 0.5 = guessing")])

    a, b = st.columns([1.5, 1], gap="medium")
    with a:
        with ui.card("card_p_compare", "Algorithms compared", "Test-set scores — the selected model is marked"):
            table = pd.DataFrame(e["comparison"]).T[METRICS]
            table.insert(0, "Selected", [n == e["best"] for n in table.index])
            st.dataframe(table.reset_index(names="Algorithm"), hide_index=True, width="stretch",
                         column_config={"Selected": st.column_config.CheckboxColumn(width="small"),
                                        **{k: st.column_config.NumberColumn(format="%.3f") for k in METRICS}})
            fig = go.Figure()
            colors = ["#0F6CBD", "#5B9BD5", "#A5C8EC"]
            for (name, row), c in zip(table.iterrows(), colors):
                fig.add_bar(name=name, x=METRICS, y=row[METRICS].values, marker_color=c)
            fig.update_yaxes(range=[0, 1])
            ui.show(ui.style(fig, 250, legend=True), "perf_bars")
    with b:
        with ui.card("card_p_cm", "Confusion matrix", f"{e['best']} on the test set"):
            cm = e["confusion_matrix"]
            labels = ["No diabetes", "Diabetes"]
            fig = go.Figure(go.Heatmap(z=cm, x=labels, y=labels, colorscale=[[0, "#EFF6FF"], [1, "#0F6CBD"]],
                                       showscale=False, text=cm, texttemplate="%{text}", textfont={"size": 22}))
            fig.update_xaxes(title="Predicted", side="bottom")
            fig.update_yaxes(title="Actual", autorange="reversed")
            ui.show(ui.style(fig, 290), "perf_cm")
            tn, fp, fn, tp = cm[0][0], cm[0][1], cm[1][0], cm[1][1]
            st.caption(f"Caught {tp} of {tp + fn} diabetes cases; {fp} false alarms among {tn + fp} healthy people.")

    st.write("")
    c, d = st.columns(2, gap="medium")
    with c:
        with ui.card("card_p_imp", "Which inputs matter most", "Drop in ROC-AUC when a feature is shuffled"):
            imp = pd.Series(e["importance"]).sort_values()
            fig = go.Figure(go.Bar(x=imp.values, y=[config.NICE_NAMES[k] for k in imp.index], orientation="h",
                                   marker_color=ui.PRIMARY))
            ui.show(ui.style(fig, 290), "perf_imp")
    with d:
        with ui.card("card_p_roc", "ROC curves", "Both selected models on the test set"):
            fig = go.Figure()
            for md, color in [("screening", "#5B9BD5"), ("detailed", "#0F6CBD")]:
                r = ev[md]
                fig.add_scatter(x=r["roc"]["fpr"], y=r["roc"]["tpr"], mode="lines", line=dict(color=color, width=2.5),
                                name=f"{config.MODES[md]['label']} (AUC {r['metrics']['ROC-AUC']:.2f})")
            fig.add_scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(color="#94A3B8", dash="dash"), name="Random guess")
            fig.update_xaxes(title="False positive rate")
            fig.update_yaxes(title="True positive rate")
            ui.show(ui.style(fig, 290, legend=True), "perf_roc")

    st.write("")
    with ui.card("card_p_how", "How the model was chosen", "Pipeline steps 4 and 5"):
        ui.steps([("Three algorithms", "Logistic Regression, Random Forest and SVM, all with class weights."),
                  ("Tune with 5-fold CV", "GridSearchCV tries each setting on 5 splits of the training set."),
                  ("Pick by F2-score", "F2 counts recall twice as much as precision — missing a case is worse than a false alarm."),
                  ("Test once", "The chosen model is scored a single time on the 20 % test set.")])
        with st.expander("Cross-validation results (training set)"):
            cv = pd.DataFrame(e["cv_results"]).rename(columns={"model": "Algorithm", "f2": "CV F2", "recall": "CV recall",
                                                                "f1": "CV F1", "roc_auc": "CV ROC-AUC", "accuracy": "CV accuracy"})
            cv["best_params"] = cv["best_params"].astype(str)
            st.dataframe(cv, hide_index=True, width="stretch")
    ui.footer()
