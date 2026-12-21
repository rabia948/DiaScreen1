"""Overview page after sign-in."""
import plotly.graph_objects as go
import streamlit as st

from src import auth, ui
from views.common import MODE_LABEL, get_models, link, user


def render():
    u = user()
    _, evaluation = get_models()
    hist = auth.get_history(u["username"])
    first = u["full_name"].split()[0]

    ui.page_header("Overview", f"Welcome back, {first}",
                   "Check your diabetes risk in about two minutes — with or without a lab test.")

    latest = hist.iloc[-1] if len(hist) else None
    ui.kpis([
        ("Assessments", len(hist), "saved in your history"),
        ("Latest risk", f"{latest['probability']:.0%}" if latest is not None else "—",
         latest["level"].title() + " risk" if latest is not None else "no result yet"),
        ("Average risk", f"{hist['probability'].mean():.0%}" if len(hist) else "—", "across all assessments"),
        ("Model recall", f"{evaluation['screening']['metrics']['Recall']:.0%}",
         "diabetes cases caught (quick mode)"),
    ])

    left, right = st.columns([1, 1.35], gap="medium")
    with left:
        with ui.card("card_latest", "Latest result", "Your most recent assessment"):
            if latest is None:
                ui.empty("No assessment yet", "Start your first one — it takes about two minutes.")
            else:
                ui.show(ui.gauge(latest["probability"], latest["level"], height=200), "dash_gauge")
                st.markdown(f"<div style='text-align:center'>{ui.level_badge(latest['level'])}"
                            f"<div class='card-sub' style='margin-top:.5rem'>{MODE_LABEL[latest['mode']]} · "
                            f"{latest['ts']:%d %b %Y, %H:%M}</div></div>", unsafe_allow_html=True)
            st.write("")
            link("assessment", "Start a new assessment", ":material/add_circle:")
    with right:
        with ui.card("card_trend", "Risk over time", "Each point is one assessment"):
            if len(hist) < 2:
                ui.empty("Not enough data yet", "Complete at least two assessments to see your trend.")
            else:
                fig = go.Figure(go.Scatter(x=hist["ts"], y=hist["probability"] * 100, mode="lines+markers",
                                           line=dict(color=ui.PRIMARY, width=2.5), marker=dict(size=8)))
                for y0, y1, c in [(0, 35, ui.GREEN), (35, 65, ui.AMBER), (65, 100, ui.RED)]:
                    fig.add_hrect(y0=y0, y1=y1, fillcolor=c, opacity=.07, line_width=0)
                fig.update_yaxes(range=[0, 100], title="Risk (%)")
                ui.show(ui.style(fig, 300), "dash_trend")

    st.write("")
    with ui.card("card_how", "How DiaScreen works"):
        ui.steps([("Enter simple details", "Age, height, weight, blood pressure and family history — no lab test needed."),
                  ("Get your risk level", "A trained machine-learning model estimates your risk as Low, Medium or High."),
                  ("See what drove it", "The factors that raised or lowered your risk, compared with a typical person."),
                  ("Know your next step", "Whether to get a blood test, personal advice and a PDF report.")])

    st.write("")
    a, b, c = st.columns(3, gap="medium")
    with a:
        with ui.card("card_q1", "What-if simulator", "See how weight or blood pressure changes move your risk."):
            link("whatif", "Open simulator", ":material/tune:")
    with b:
        with ui.card("card_q2", "Batch screening", "Screen a whole group from one CSV file."):
            link("batch", "Open batch screening", ":material/groups:")
    with c:
        with ui.card("card_q3", "About the data", "The dataset behind the models, explained."):
            link("dataset", "Open dataset overview", ":material/dataset:")
    ui.footer()
