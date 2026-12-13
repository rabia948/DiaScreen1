"""Overview page after sign-in."""
import plotly.graph_objects as go
import streamlit as st

from src import auth, ui
from views.common import MODE_LABEL, link, user


def render():
    u = user()
    hist = auth.get_history(u["username"])
    ui.page_header(f"Welcome, {u['full_name'].split()[0]}")

    latest = hist.iloc[-1] if len(hist) else None
    ui.kpis([
        ("Assessments", len(hist), ""),
        ("Latest risk", f"{latest['probability']:.0%}" if latest is not None else "—",
         latest["level"].title() if latest is not None else ""),
        ("Average risk", f"{hist['probability'].mean():.0%}" if len(hist) else "—", ""),
    ])

    left, right = st.columns([1, 1.4], gap="medium")
    with left:
        with ui.card("card_latest", "Latest result"):
            if latest is None:
                ui.empty("No assessment yet", "")
            else:
                ui.show(ui.gauge(latest["probability"], latest["level"], height=200), "dash_gauge")
                st.markdown(f"<div style='text-align:center'>{ui.level_badge(latest['level'])}"
                            f"<div class='card-sub' style='margin-top:.5rem'>{MODE_LABEL[latest['mode']]} · "
                            f"{latest['ts']:%d %b %Y}</div></div>", unsafe_allow_html=True)
            st.write("")
            link("assessment", "New assessment", ":material/add_circle:")
    with right:
        with ui.card("card_trend", "Risk over time"):
            if len(hist) < 2:
                ui.empty("Not enough data yet", "")
            else:
                fig = go.Figure(go.Scatter(x=hist["ts"], y=hist["probability"] * 100, mode="lines+markers",
                                           line=dict(color=ui.PRIMARY, width=2.5), marker=dict(size=8)))
                for y0, y1, c in [(0, 35, ui.GREEN), (35, 65, ui.AMBER), (65, 100, ui.RED)]:
                    fig.add_hrect(y0=y0, y1=y1, fillcolor=c, opacity=.07, line_width=0)
                fig.update_yaxes(range=[0, 100], title="Risk (%)")
                ui.show(ui.style(fig, 300), "dash_trend")
