"""One-page PDF report of an assessment (fpdf2)."""
from datetime import datetime

from fpdf import FPDF

from src import config

LEVEL_RGB = {"LOW": (22, 163, 74), "MEDIUM": (217, 119, 6), "HIGH": (220, 38, 38)}
NAVY, MUTED, LINE = (15, 23, 42), (100, 116, 139), (226, 232, 240)


def _t(text):
    """Core PDF fonts only support Latin-1 characters."""
    return (str(text).replace("—", "-").replace("–", "-").replace("’", "'").replace("µ", "u")
            .encode("latin-1", "replace").decode("latin-1"))


def build_pdf(user_name, r):
    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.add_page()
    W = pdf.w - pdf.l_margin - pdf.r_margin

    # header band
    pdf.set_fill_color(15, 108, 189)
    pdf.rect(0, 0, pdf.w, 30, "F")
    if config.LOGO.exists():
        pdf.set_fill_color(255, 255, 255)
        pdf.rect(pdf.l_margin - 1, 5, 23, 20, "F", round_corners=True, corner_radius=2)
        pdf.image(str(config.LOGO), x=pdf.l_margin, y=6.5, h=17)
    pdf.set_xy(pdf.l_margin + 26, 8)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 17)
    pdf.cell(0, 8, "DiaScreen - Diabetes Risk Report", new_x="LMARGIN", new_y="NEXT")
    pdf.set_x(pdf.l_margin + 26)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(0, 6, "Air University, Kamra Campus - AI semester project")
    pdf.set_y(36)

    pdf.set_text_color(*MUTED)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(W / 2, 6, _t(f"Prepared for: {user_name}"))
    pdf.cell(W / 2, 6, _t(f"Date: {datetime.now():%d %b %Y, %H:%M}"), align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # result box
    y = pdf.get_y()
    pdf.set_fill_color(*LEVEL_RGB[r["level"]])
    pdf.rect(pdf.l_margin, y, W, 24, "F")
    pdf.set_xy(pdf.l_margin + 6, y + 4)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(W / 2, 9, _t(f"{r['level']} RISK"))
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(W / 2 - 12, 9, f"{r['prob']:.0%}", align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.set_x(pdf.l_margin + 6)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(W - 12, 7, _t(f"{r['mode_label']}  |  Model: {r['model']}  |  estimated probability of diabetes"))
    pdf.set_y(y + 30)

    def heading(text):
        pdf.set_text_color(*NAVY)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, _t(text), new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(*LINE)
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.l_margin + W, pdf.get_y())
        pdf.ln(2)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(30, 41, 59)

    heading("Recommended next step")
    pdf.multi_cell(W, 5.5, _t(r["next_step"]), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    heading("Information you entered")
    pdf.set_draw_color(*LINE)
    for i, (k, v) in enumerate(r["inputs"].items()):
        pdf.set_fill_color(248, 250, 252) if i % 2 == 0 else pdf.set_fill_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.cell(60, 7, _t(k), border="B", fill=True)
        pdf.set_font("Helvetica", "", 9.5)
        pdf.cell(W - 60, 7, _t(v), border="B", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    heading("Main factors behind this result")
    for name, val in r["factors"]:
        direction = "raises" if val > 0 else "lowers"
        pdf.cell(0, 6, _t(f"-  {name} {direction} the risk by {abs(val) * 100:.1f} percentage points"),
                 new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    heading("Personal advice")
    for tip in r["advice"]:
        pdf.multi_cell(W, 5.5, _t(f"-  {tip}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    pdf.set_font("Helvetica", "I", 8.5)
    pdf.set_text_color(*MUTED)
    pdf.multi_cell(W, 4.5, "Disclaimer: DiaScreen is a screening aid built for an academic project. It is NOT a "
                           "medical diagnosis. Only a blood test (fasting glucose or HbA1c) can confirm diabetes. "
                           "Please consult a doctor.", new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
