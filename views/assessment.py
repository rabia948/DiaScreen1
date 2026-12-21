"""Risk assessment form and result."""
import plotly.graph_objects as go
import streamlit as st

from src import auth, config, ui
from src.predict import advice, bmi_category, bp_text, explain, next_step, probability, risk_level
from src.report import build_pdf
from views.common import get_models, user


def _form(mode):
    # No st.form here on purpose: outside a form every widget reruns the page at once, so choosing
    # "Male" or ticking "I don't know it" can grey out the related fields immediately.
    c1, c2, c3 = st.columns(3)
    age = c1.number_input("Age (years)", 18, 100, 35, key="f_age")
    sex = c2.selectbox("Sex", ["Female", "Male"], key="f_sex")
    if sex == "Male":
        c3.number_input("Pregnancies", value=None, placeholder="—", disabled=True, help="Not applicable for men.", key="f_preg_off")
        preg = 0
    else:
        preg = c3.number_input("Pregnancies", 0, 20, 0, key="f_preg")
    c1, c2, c3 = st.columns(3)
    height = c1.number_input("Height (cm)", 100, 220, 165, key="f_height")
    weight = c2.number_input("Weight (kg)", 30, 250, 70, key="f_weight")
    family = c3.selectbox("Family history", list(config.FAMILY_HISTORY), key="f_family")

    st.markdown('<div class="field-label">Blood pressure <span>mm Hg, written as upper / lower, '
                'for example 120/80</span></div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c3:
        st.markdown('<div style="height:1.9rem"></div>', unsafe_allow_html=True)
        bp_unknown = st.checkbox("I don't know it", key="f_bp_unknown")
    sys_help = "The first, bigger number on the monitor."
    dia_help = ("The second, smaller number. The risk model uses this one, because the "
                "training data only recorded diastolic pressure.")
    if bp_unknown:
        c1.number_input("Upper (systolic)", value=None, placeholder="—", disabled=True, help=sys_help, key="f_sys_off")
        c2.number_input("Lower (diastolic)", value=None, placeholder="—", disabled=True, help=dia_help, key="f_dia_off")
        sys_bp = dia_bp = 0
    else:
        sys_bp = c1.number_input("Upper (systolic)", 70, 250, 120, help=sys_help, key="f_sys")
        dia_bp = c2.number_input("Lower (diastolic)", 40, 150, 80, help=dia_help, key="f_dia")

    lab = {}
    if mode == "detailed":
        c1, c2, c3 = st.columns(3)
        lab["Glucose"] = c1.number_input("Glucose (mg/dL)", 0, 300, 110, key="f_glu")
        lab["Insulin"] = c2.number_input("Insulin (µU/mL)", 0, 900, 0, help="0 if not tested.", key="f_ins")
        lab["SkinThickness"] = c3.number_input("Skin-fold thickness (mm)", 0, 100, 0, help="0 if not measured.",
                                               key="f_skin")
    submitted = st.button("Check my risk", type="primary", width="stretch")

    if submitted and not bp_unknown and sys_bp <= dia_bp:
        st.error(f"{sys_bp}/{dia_bp} is not possible: the upper number must be bigger than the lower one.")
        submitted = False
    return submitted, dict(age=age, sex=sex, preg=preg, height=height, weight=weight, sys_bp=sys_bp,
                           bp=dia_bp, family=family, lab=lab)


def _evaluate(mode, v):
    models, evaluation = get_models()
    bmi = round(v["weight"] / ((v["height"] / 100) ** 2), 1)
    row = {"Age": v["age"], "BMI": bmi, "BloodPressure": v["bp"], "Pregnancies": v["preg"],
           "DiabetesPedigreeFunction": config.FAMILY_HISTORY[v["family"]], **v["lab"]}
    feats = config.MODES[mode]["features"]
    p = probability(models[mode], row, feats)
    level = risk_level(p)
    factors = explain(models[mode], row, feats, evaluation[mode]["medians"]).head(5)
    inputs = {"Age": f"{v['age']} years", "Sex": v["sex"], "Height / weight": f"{v['height']} cm / {v['weight']} kg",
              "BMI": f"{bmi} ({bmi_category(bmi)})", "Blood pressure": bp_text(v["sys_bp"], v["bp"]),
              "Pregnancies": "Not applicable" if v["sex"] == "Male" else str(v["preg"]), "Family history": v["family"]}
    if mode == "detailed":
        inputs.update({"Glucose": f"{v['lab']['Glucose']} mg/dL" if v["lab"]["Glucose"] else "not known",
                       "Insulin": f"{v['lab']['Insulin']} µU/mL" if v["lab"]["Insulin"] else "not known"})
    return {"prob": p, "level": level, "mode": mode, "mode_label": config.MODES[mode]["long"],
            "model": evaluation[mode]["best"], "next_step": next_step(level), "inputs": inputs,
            "factors": list(factors.items()), "advice": advice(v["age"], bmi, v["sys_bp"], v["bp"], v["family"], mode),
            "row": row, "feats": feats, "bmi": bmi, **v}


def render():
    ui.page_header("New assessment")
    choice = st.segmented_control("Mode", ["Quick screening", "Detailed (with lab report)"],
                                  default="Quick screening", label_visibility="collapsed")
    mode = "detailed" if choice and choice.startswith("Detailed") else "screening"

    left, right = st.columns([1.45, 1], gap="medium")
    with left:
        with ui.card("card_form"):
            submitted, values = _form(mode)
    if submitted:
        res = _evaluate(mode, values)
        st.session_state.last_result = res
        auth.save_assessment(user()["username"], mode, res["prob"], res["level"], res["inputs"])
    res = st.session_state.get("last_result")
    if res and res["mode"] != mode:
        res = None

    with right:
        with ui.card("card_result", "Result"):
            if not res:
                ui.empty("No result yet", "")
            else:
                st.markdown(f"<div style='text-align:center'>{ui.level_badge(res['level'])}</div>",
                            unsafe_allow_html=True)
                ui.show(ui.gauge(res["prob"], res["level"], height=210), "res_gauge")
                ui.note(res["next_step"], {"LOW": "ok", "MEDIUM": "warn", "HIGH": "warn"}[res["level"]])
                st.write("")
                st.download_button("Download PDF report", build_pdf(user()["full_name"], res),
                                   file_name="DiaScreen_report.pdf", mime="application/pdf",
                                   icon=":material/picture_as_pdf:", width="stretch")

    if not res:
        return

    st.write("")
    a, b = st.columns(2, gap="medium")
    with a:
        with ui.card("card_factors", "What affected your result"):
            names = [n for n, _ in res["factors"]][::-1]
            vals = [v * 100 for _, v in res["factors"]][::-1]
            span = max(abs(v) for v in vals) or 1
            fig = go.Figure(go.Bar(x=vals, y=names, orientation="h", marker_color=[ui.RED if v > 0 else ui.GREEN for v in vals],
                                   text=[f"{v:+.1f}" for v in vals], textposition="outside", cliponaxis=False))
            fig.update_xaxes(title="Effect on risk (percentage points)",
                             range=[min(min(vals), 0) - span * .25, max(max(vals), 0) + span * .25])
            ui.show(ui.style(fig, 260), "res_factors")
    with b:
        with ui.card("card_advice", "Advice"):
            for tip in res["advice"][:4]:
                st.markdown(f"- {tip}")
    st.caption("Screening aid only — not a medical diagnosis.")
