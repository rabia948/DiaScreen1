"""What-if simulator: change weight, blood pressure or glucose and watch the risk move."""
import plotly.graph_objects as go
import streamlit as st

from src import ui
from src.predict import bmi_category, bp_text, probability, risk_level
from views.common import get_clean_data, get_models, link


def _clamp(v, lo, hi):
    return int(min(max(v, lo), hi))


def render():
    ui.page_header("What-if simulator", "Move the sliders to see how your risk would change. "
                                        "Everything else from your last assessment stays the same.")
    res = st.session_state.get("last_result")
    if not res:
        with ui.card("card_wi_empty"):
            ui.empty("No assessment yet", "Do an assessment first, then come back here.")
            link("assessment", "New assessment", ":material/add_circle:")
        return

    models, _ = get_models()
    model = models[res["mode"]]
    mode, feats, row = res["mode"], res["feats"], dict(res["row"])
    height_m = res["height"] / 100
    bp_known = res["bp"] > 0
    base = probability(model, row, feats)
    data = get_clean_data()
    max_bmi, max_dia = data["BMI"].max(), data["BloodPressure"].max()

    left, right = st.columns([1.2, 1], gap="medium")
    with left:
        with ui.card("card_wi_controls"):
            weight = st.slider("Weight (kg)", 30, 200, _clamp(res["weight"], 30, 200))
            new = dict(row)
            new["BMI"] = round(weight / height_m ** 2, 1)
            st.caption(f"BMI {new['BMI']} · {bmi_category(new['BMI'])}")

            st.markdown('<div class="field-label">Blood pressure</div>', unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            sys_bp = c1.slider("Upper (systolic)", 90, 220, _clamp(res.get("sys_bp") or 120, 90, 220),
                               disabled=not bp_known)
            dia_bp = c2.slider("Lower (diastolic)", 50, 130, _clamp(res["bp"] or 80, 50, 130),
                               disabled=not bp_known)
            if not bp_known:
                st.caption("You didn't enter your blood pressure, so it can't be changed here.")
            elif sys_bp <= dia_bp:
                st.warning(f"{sys_bp}/{dia_bp} isn't possible: the upper number must be bigger. "
                           "Using your original blood pressure.")
            else:
                new["BloodPressure"] = dia_bp
                st.caption(bp_text(sys_bp, dia_bp))

            if mode == "detailed" and row.get("Glucose", 0) > 0:
                new["Glucose"] = st.slider("Glucose (mg/dL)", 60, 250, _clamp(row["Glucose"], 60, 250))

            p = probability(model, new, feats)
            outside = []
            if new["BMI"] > max_bmi:
                outside.append(f"BMI above {max_bmi:.0f}")
            if new.get("BloodPressure", 0) > max_dia:
                outside.append(f"lower blood pressure above {max_dia:.0f}")
            if outside:
                ui.note(f"Nobody in the training data had {' or '.join(outside)}, so the model can't tell how much "
                        "higher the risk gets beyond that point. Treat the result as <b>at least</b> this high.",
                        "warn")
            st.caption("Only the lower (diastolic) blood pressure number goes into the model, because that is "
                       "the only one the training data recorded. In that data its effect on diabetes risk is "
                       "small; weight and glucose matter much more.")

    with right:
        with ui.card("card_wi_result"):
            level = risk_level(p)
            st.markdown(f"<div style='text-align:center'>{ui.level_badge(level)}</div>", unsafe_allow_html=True)
            ui.show(ui.gauge(p, level, height=210), "wi_gauge")
            ui.kpis([("Before", f"{base:.0%}", ""), ("Change", f"{(p - base) * 100:+.1f} pts", "")])

    # risk across the whole weight range, with today's settings for everything else
    st.write("")
    with ui.card("card_wi_curve", "Risk at different weights", "Other values as set above"):
        weights = list(range(30, 201, 5))
        probs = [probability(model, {**new, "BMI": round(w / height_m ** 2, 1)}, feats) * 100 for w in weights]
        fig = go.Figure(go.Scatter(x=weights, y=probs, mode="lines", line=dict(color=ui.PRIMARY, width=2.5),
                                   hovertemplate="%{x} kg: %{y:.0f}%<extra></extra>"))
        fig.add_scatter(x=[weight], y=[p * 100], mode="markers", marker=dict(size=12, color=ui.LEVEL_COLOR[level]),
                        hovertemplate="Now: %{y:.0f}%<extra></extra>")
        for y0, y1, c in [(0, 35, ui.GREEN), (35, 65, ui.AMBER), (65, 100, ui.RED)]:
            fig.add_hrect(y0=y0, y1=y1, fillcolor=c, opacity=.07, line_width=0)
        fig.update_xaxes(title="Weight (kg)")
        fig.update_yaxes(range=[0, 100], title="Risk (%)")
        ui.show(ui.style(fig, 260), "wi_curve")
