"""What-if simulator: change weight, blood pressure or glucose and watch the risk move."""
import streamlit as st

from src import ui
from src.predict import bmi_category, probability, risk_level
from views.common import get_models, link


def render():
    ui.page_header("What-if simulator")
    res = st.session_state.get("last_result")
    if not res:
        with ui.card("card_wi_empty"):
            ui.empty("No assessment yet", "")
            link("assessment", "New assessment", ":material/add_circle:")
        return

    models, _ = get_models()
    mode, feats, row = res["mode"], res["feats"], dict(res["row"])
    base = probability(models[mode], row, feats)

    left, right = st.columns([1.2, 1], gap="medium")
    with left:
        with ui.card("card_wi_controls"):
            weight = st.slider("Weight (kg)", 30, 200, int(res["weight"]))
            bp = st.slider("Blood pressure (mm Hg)", 40, 140, int(max(res["bp"], 40)), disabled=res["bp"] == 0)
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
            st.caption(f"BMI {new['BMI']} ({bmi_category(new['BMI'])})")
    with right:
        with ui.card("card_wi_result"):
            level = risk_level(p)
            st.markdown(f"<div style='text-align:center'>{ui.level_badge(level)}</div>", unsafe_allow_html=True)
            ui.show(ui.gauge(p, level, height=210), "wi_gauge")
            ui.kpis([("Before", f"{base:.0%}", ""), ("Change", f"{(p - base) * 100:+.1f} pts", "")])
