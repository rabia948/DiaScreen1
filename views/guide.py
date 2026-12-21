"""General health information about diabetes."""
import streamlit as st

from src import ui

SECTIONS = {
    "Warning signs": ["Feeling very thirsty and urinating often", "Unusual tiredness", "Blurred vision",
                      "Cuts that heal slowly or frequent infections", "Unexplained weight loss",
                      "Many people have **no symptoms at all** — that is why screening matters."],
    "Food": ["Choose whole-wheat roti, brown rice, oats and pulses", "Fill half the plate with vegetables",
             "Limit sugary tea, soft drinks, sweets and fried snacks", "Eat smaller portions and don't skip meals"],
    "Activity": ["About 30 minutes of brisk walking on most days", "Take the stairs; avoid sitting for long periods",
                 "Add light strength exercises twice a week"],
    "When to get tested": ["Adults over 45 — regularly, even without symptoms",
                           "Earlier if you are overweight, have high blood pressure or a parent/sibling with diabetes",
                           "Common tests: fasting blood sugar and HbA1c", "Always follow your doctor's advice"],
}


def render():
    ui.page_header("Help", "Health guide", "Simple, general information about type 2 diabetes.")
    cols = st.columns(2, gap="medium")
    for i, (title, items) in enumerate(SECTIONS.items()):
        with cols[i % 2]:
            with ui.card(f"card_g{i}", title):
                st.markdown("\n".join(f"- {t}" for t in items))
            st.write("")
    ui.disclaimer()
    ui.footer()
