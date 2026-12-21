"""Project information."""
import streamlit as st

from src import ui


def render():
    ui.page_header("Help", "About the project", "AI-based early diabetes risk prediction for people in Pakistan.")
    a, b = st.columns([1.4, 1], gap="medium")
    with a:
        with ui.card("card_a_idea", "The idea"):
            st.markdown("Many people in Pakistan never get tested for diabetes because of cost, distance or lack of "
                        "awareness. DiaScreen acts as a **filter before the blood test**: a person enters simple "
                        "details and learns whether a test is needed. A second, detailed mode uses lab values for "
                        "people who already have a report.")
        st.write("")
        with ui.card("card_a_method", "Method"):
            ui.steps([("Understand", "Explore the data"), ("Clean & split", "Fix zeros, 80/20 split"),
                      ("Visualize", "EDA charts"), ("Train", "3 algorithms, 5-fold CV"), ("Evaluate", "Unseen test set")])
    with b:
        with ui.card("card_a_info", "Project details"):
            ui.facts([("Institution", "Air University, Aerospace &amp; Aviation Campus, Kamra"),
                      ("Department", "Computer Science"),
                      ("Course", "Artificial Intelligence — semester project"),
                      ("Dataset", "Pima Indians Diabetes Database (768 people)"),
                      ("Algorithms", "Logistic Regression, Random Forest, SVM"),
                      ("Tools", "Python, scikit-learn, pandas, Streamlit, Plotly, SQLite")])
        st.write("")
        with ui.card("card_a_limits", "Limitations"):
            st.markdown("- Training data: women aged 21+ from one community\n"
                        "- Quick screening is less accurate than the detailed mode\n"
                        "- A screening aid — **not** a medical diagnosis")
    ui.footer()
