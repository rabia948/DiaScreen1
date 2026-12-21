"""All past assessments of the signed-in user."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import auth, ui
from views.common import MODE_LABEL, link, user


def render():
    u = user()
    ui.page_header("Records", "My history", "Every assessment you have saved, newest first.")
    hist = auth.get_history(u["username"])
    if hist.empty:
        with ui.card("card_h_empty"):
            ui.empty("No assessments yet", "Your results will appear here after your first assessment.")
            link("assessment", "Start a new assessment", ":material/stethoscope:")
        ui.footer()
        return

    ui.kpis([("Assessments", len(hist), f"since {hist['ts'].min():%d %b %Y}"),
             ("Latest", f"{hist.iloc[-1]['probability']:.0%}", hist.iloc[-1]["level"].title() + " risk"),
             ("Lowest", f"{hist['probability'].min():.0%}", ""),
             ("Highest", f"{hist['probability'].max():.0%}", "")])
    a, b = st.columns([2, 1], gap="medium")
    with a:
        with ui.card("card_h_trend", "Risk over time"):
            fig = go.Figure(go.Scatter(x=hist["ts"], y=hist["probability"] * 100, mode="lines+markers",
                                       line=dict(color=ui.PRIMARY, width=2.5), marker=dict(size=8)))
            for y0, y1, c in [(0, 35, ui.GREEN), (35, 65, ui.AMBER), (65, 100, ui.RED)]:
                fig.add_hrect(y0=y0, y1=y1, fillcolor=c, opacity=.07, line_width=0)
            fig.update_yaxes(range=[0, 100], title="Risk (%)")
            ui.show(ui.style(fig, 280), "hist_trend")
    with b:
        with ui.card("card_h_levels", "Risk levels"):
            counts = hist["level"].value_counts().reindex(["LOW", "MEDIUM", "HIGH"]).fillna(0)
            fig = go.Figure(go.Pie(labels=[l.title() for l in counts.index], values=counts.values, hole=.62,
                                   marker_colors=[ui.GREEN, ui.AMBER, ui.RED], sort=False, textinfo="value"))
            ui.show(ui.style(fig, 280, legend=True), "hist_pie")

    st.write("")
    table = pd.DataFrame({"Date": hist["ts"].dt.strftime("%d %b %Y, %H:%M"), "Mode": hist["mode"].map(MODE_LABEL),
                          "Risk %": (hist["probability"] * 100).round(1), "Level": hist["level"].str.title()}).iloc[::-1]
    with ui.card("card_h_table", "All assessments"):
        st.dataframe(table, hide_index=True, width="stretch",
                     column_config={"Risk %": st.column_config.ProgressColumn("Risk", format="%.0f%%",
                                                                               min_value=0, max_value=100)})
        st.download_button("Download history (CSV)", table.to_csv(index=False), file_name="my_history.csv",
                           mime="text/csv", icon=":material/download:")
    st.write("")
    with st.expander("Delete my history"):
        st.write("This permanently removes all your saved assessments.")
        if st.checkbox("I understand this cannot be undone"):
            if st.button("Delete all history", type="primary"):
                auth.clear_history(u["username"])
                st.session_state.pop("last_result", None)
                st.rerun()
    ui.footer()
