"""All past assessments of the signed-in user."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import auth, ui
from views.common import MODE_LABEL, link, user


def render():
    u = user()
    ui.page_header("My history")
    hist = auth.get_history(u["username"])
    if hist.empty:
        with ui.card("card_h_empty"):
            ui.empty("No assessments yet", "")
            link("assessment", "New assessment", ":material/add_circle:")
        return

    with ui.card("card_h_trend", "Risk over time"):
        fig = go.Figure(go.Scatter(x=hist["ts"], y=hist["probability"] * 100, mode="lines+markers",
                                   line=dict(color=ui.PRIMARY, width=2.5), marker=dict(size=8)))
        for y0, y1, c in [(0, 35, ui.GREEN), (35, 65, ui.AMBER), (65, 100, ui.RED)]:
            fig.add_hrect(y0=y0, y1=y1, fillcolor=c, opacity=.07, line_width=0)
        fig.update_yaxes(range=[0, 100], title="Risk (%)")
        ui.show(ui.style(fig, 260), "hist_trend")

    st.write("")
    table = pd.DataFrame({"Date": hist["ts"].dt.strftime("%d %b %Y, %H:%M"), "Mode": hist["mode"].map(MODE_LABEL),
                          "Risk %": (hist["probability"] * 100).round(1), "Level": hist["level"].str.title()}).iloc[::-1]
    with ui.card("card_h_table", "All assessments"):
        st.dataframe(table, hide_index=True, width="stretch",
                     column_config={"Risk %": st.column_config.ProgressColumn("Risk", format="%.0f%%",
                                                                               min_value=0, max_value=100)})
        c1, c2, _ = st.columns([1, 1, 2])
        c1.download_button("Download CSV", table.to_csv(index=False), file_name="my_history.csv",
                           mime="text/csv", icon=":material/download:", width="stretch")
        with c2.popover("Delete history", icon=":material/delete:", width="stretch"):
            st.write("Delete all saved assessments?")
            if st.button("Yes, delete", type="primary"):
                auth.clear_history(u["username"])
                st.session_state.pop("last_result", None)
                st.rerun()
