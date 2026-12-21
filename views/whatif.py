"""What-if simulator: change weight, blood pressure or glucose and watch the risk move."""
import streamlit as st

from src import ui
from src.predict import bmi_category, probability, risk_level
from views.common import get_models, link


def render():
    ui.page_header("Screening", "What-if simulator",
                   "Starts from your latest assessment. Move the sliders to see how changes could affect your risk.")
    res = st.session_state.get("last_result")
    if not res:
        with ui.card("card_wi_empty"):
            ui.empty("No assessment in this session", "Complete a risk assessment first — the simulator starts from it.")
            link("assessment", "Go to new assessment", ":material/stethoscope:")
        ui.footer()
        return

    models, _ = get_models()
    mode, feats, row = res["mode"], res["feats"], dict(res["row"])
    base = probability(models[mode], row, feats)

    left, right = st.columns([1.2, 1], gap="medium")
    with left:
        with ui.card("card_wi_controls", "Change your numbers", "Your original values are pre-filled"):
            weight = st.slider("Weight (kg)", 30, 200, int(res["weight"]))
            bp = st.slider("Blood pressure — lower number (mm Hg)", 40, 140, int(max(res["bp"], 40)),
                           disabled=res["bp"] == 0, help="Disabled because you entered 0 (unknown).")
            glucose = None
            if mode == "detailed" and row.get("Glucose", 0) > 0:
                glucose = st.slider("Glucose (mg/dL)", 60, 250, int(row["Glucose"]))
            new = dict(row)
            new["BMI"] = round(weight / ((res["height"] / 100) ** 2), 1)
            if res["bp"] > 0:
                new["BloodPressure"] = bp
            if glucose is not None:
                new["Glucose"] = glucose
            p = probability(models[mode], new, feats)
            ui.facts([("Original BMI", f"{res['bmi']} ({bmi_category(res['bmi'])})"),
                      ("New BMI", f"{new['BMI']} ({bmi_category(new['BMI'])})"),
                      ("Model", f"{res['mode_label']}")])
    with right:
        with ui.card("card_wi_result", "Simulated risk"):
            level = risk_level(p)
            st.markdown(f"<div style='text-align:center'>{ui.level_badge(level)}</div>", unsafe_allow_html=True)
            ui.show(ui.gauge(p, level, height=210), "wi_gauge")
            delta = (p - base) * 100
            ui.kpis([("Original", f"{base:.0%}", res["level"].title() + " risk"),
                     ("Change", f"{delta:+.1f} pts", "lower is better")])
    st.write("")
    ui.note("Illustrative only: the model learned patterns from a dataset; it cannot promise that a change "
            "will have exactly this effect.", "info")
    ui.footer()
