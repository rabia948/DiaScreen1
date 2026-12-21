"""Risk assessment form and result."""
import plotly.graph_objects as go
import streamlit as st

from src import auth, config, ui
from src.predict import (advice, bmi_category, explain, next_step, percentile, probability,
                         risk_level, similar_people)
from src.report import build_pdf
from views.common import get_clean_data, get_models, link, user


def _form(mode):
    detailed = mode == "detailed"
    with st.form("assess_form", border=False):
        st.markdown('<div class="card-title">1 · About you</div>', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        age = c1.number_input("Age (years)", 18, 100, 35)
        sex = c2.selectbox("Sex", ["Female", "Male"])
        preg = c3.number_input("Pregnancies", 0, 20, 0, help="Enter 0 if none or male.")

        st.markdown('<div class="card-title" style="margin-top:.6rem">2 · Body measurements</div>',
                    unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        height = c1.number_input("Height (cm)", 100, 220, 165)
        weight = c2.number_input("Weight (kg)", 30, 250, 70)
        bp = c3.number_input("Blood pressure (mm Hg)", 0, 160, 75,
                             help="The LOWER (diastolic) number from a BP machine, e.g. 80 in 120/80. Enter 0 if unknown.")

        st.markdown('<div class="card-title" style="margin-top:.6rem">3 · Family history'
                    + (" & lab values" if detailed else "") + "</div>", unsafe_allow_html=True)
        family = st.selectbox("Has anyone in your family had diabetes?", list(config.FAMILY_HISTORY))
        lab = {}
        if detailed:
            c1, c2, c3 = st.columns(3)
            lab["Glucose"] = c1.number_input("Glucose (mg/dL)", 0, 300, 110,
                                             help="2-hour glucose from an oral glucose tolerance test.")
            lab["Insulin"] = c2.number_input("Insulin (µU/mL)", 0, 900, 0, help="0 if not tested.")
            lab["SkinThickness"] = c3.number_input("Skin-fold thickness (mm)", 0, 100, 0, help="0 if not measured.")
        submitted = st.form_submit_button("Check my risk", type="primary", width="stretch",
                                          icon=":material/monitor_heart:")
    return submitted, dict(age=age, sex=sex, preg=preg, height=height, weight=weight, bp=bp,
                           family=family, lab=lab)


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
              "BMI": f"{bmi} ({bmi_category(bmi)})", "Blood pressure": f"{v['bp']} mm Hg" if v["bp"] else "not known",
              "Pregnancies": str(v["preg"]), "Family history": v["family"]}
    if mode == "detailed":
        inputs.update({"Glucose": f"{v['lab']['Glucose']} mg/dL" if v["lab"]["Glucose"] else "not known",
                       "Insulin": f"{v['lab']['Insulin']} µU/mL" if v["lab"]["Insulin"] else "not known"})
    return {"prob": p, "level": level, "mode": mode, "mode_label": config.MODES[mode]["long"],
            "model": evaluation[mode]["best"], "next_step": next_step(level), "inputs": inputs,
            "factors": list(factors.items()), "advice": advice(v["age"], bmi, v["bp"], v["family"], mode),
            "row": row, "feats": feats, "bmi": bmi, **v}


def _result(res):
    st.markdown(f"<div style='text-align:center;margin-top:.2rem'>{ui.level_badge(res['level'])}</div>",
                unsafe_allow_html=True)
    ui.show(ui.gauge(res["prob"], res["level"], height=210), "res_gauge")
    st.markdown(f"<div class='card-sub' style='text-align:center'>Estimated probability of diabetes<br>"
                f"{res['mode_label']} · {res['model']}</div>", unsafe_allow_html=True)
    st.write("")
    ui.note(f"<b>Next step.</b> {res['next_step']}", {"LOW": "ok", "MEDIUM": "warn", "HIGH": "warn"}[res["level"]])
    if res["sex"] == "Male":
        st.write("")
        ui.note("The training data contains only women, so this estimate is less reliable for men.", "info")


def render():
    ui.page_header("Screening", "New risk assessment",
                   "Answer a few questions. Choose quick mode if you have no lab report.")
    mode_name = st.segmented_control("Mode", ["Quick screening", "Detailed (with lab report)"],
                                     default="Quick screening", label_visibility="collapsed")
    mode = "detailed" if mode_name and mode_name.startswith("Detailed") else "screening"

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
        with ui.card("card_result", "Your result"):
            if res:
                _result(res)
            else:
                ui.empty("No result yet", "Fill in the form and press “Check my risk”.")

    if not res:
        st.write("")
        ui.disclaimer()
        ui.footer()
        return

    st.write("")
    a, b = st.columns(2, gap="medium")
    with a:
        with ui.card("card_factors", "What affected your result",
                     "Compared with a typical person in the dataset"):
            names = [n for n, _ in res["factors"]][::-1]
            vals = [v * 100 for _, v in res["factors"]][::-1]
            fig = go.Figure(go.Bar(x=vals, y=names, orientation="h", marker_color=[ui.RED if v > 0 else ui.GREEN for v in vals],
                                   text=[f"{v:+.1f}" for v in vals], textposition="outside", cliponaxis=False))
            span = max(abs(v) for v in vals) if vals else 1
            fig.update_xaxes(title="Effect on risk (percentage points)", range=[min(min(vals), 0) - span * .25,
                                                                               max(max(vals), 0) + span * .25])
            ui.show(ui.style(fig, 270), "res_factors")
            st.caption("Red pushes your risk up, green pulls it down.")
    with b:
        with ui.card("card_advice", "Personal advice"):
            for tip in res["advice"]:
                st.markdown(f"- {tip}")

    st.write("")
    data = get_clean_data()
    sim = similar_people(data, res["age"], res["bmi"])
    with ui.card("card_compare", "How you compare with the dataset", "Based on 768 people in the training data"):
        ui.kpis([("Your BMI percentile", f"{percentile(data, 'BMI', res['bmi']):.0f}th", f"BMI {res['bmi']}"),
                 ("Your age percentile", f"{percentile(data, 'Age', res['age']):.0f}th", f"{res['age']} years"),
                 ("Diabetes rate, similar people", f"{sim['rate']:.0%}" if sim else "—",
                  f"{sim['n']} people of similar age and BMI" if sim else "too few similar people")])
        if sim:
            st.caption(f"Similar = age within ±7 years and BMI within ±3. The overall rate in the dataset is {sim['overall']:.0%}.")

    st.write("")
    c1, c2, _ = st.columns([1, 1, 1.4])
    c1.download_button("Download PDF report", build_pdf(user()["full_name"], res), file_name="DiaScreen_report.pdf",
                       mime="application/pdf", type="primary", icon=":material/picture_as_pdf:", width="stretch")
    with c2:
        link("whatif", "Try the what-if simulator", ":material/tune:")
    st.write("")
    ui.disclaimer()
    ui.footer()
