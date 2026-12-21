"""Shared look & feel: one stylesheet and small building blocks used by every page,
so all pages share the same header, cards, KPI tiles, notes and chart style."""
import base64
from contextlib import contextmanager

import plotly.graph_objects as go
import streamlit as st

from src import config

PRIMARY, INK, MUTED, BORDER = "#0F6CBD", "#0F172A", "#64748B", "#E2E8F0"
LEVEL_COLOR = {"LOW": "#16A34A", "MEDIUM": "#D97706", "HIGH": "#DC2626"}
GREEN, AMBER, RED = LEVEL_COLOR["LOW"], LEVEL_COLOR["MEDIUM"], LEVEL_COLOR["HIGH"]
PLOT_CONFIG = {"displayModeBar": False}

CSS = f"""
<style>
:root {{ --primary:{PRIMARY}; --ink:{INK}; --muted:{MUTED}; --border:{BORDER}; }}
.block-container {{ max-width: 1200px; padding-top: 2.2rem; padding-bottom: 3rem; }}
#MainMenu, footer, [data-testid="stStatusWidget"] {{ visibility: hidden; }}

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] {{ background:#FFFFFF; border-right:1px solid var(--border); }}
[data-testid="stSidebarNavSeparator"] {{ display:none; }}
[data-testid="stNavSectionHeader"] {{ font-size:.7rem !important; letter-spacing:.08em; text-transform:uppercase;
    color:#94A3B8 !important; font-weight:700; margin-top:.6rem; }}
[data-testid="stSidebarNavLink"] {{ border-radius:8px; padding:.35rem .6rem; }}
[data-testid="stSidebarNavLink"][aria-current="page"] {{ background:#EAF2FB; }}
[data-testid="stSidebarNavLink"][aria-current="page"] span {{ color:var(--primary) !important; font-weight:600; }}
.user-box {{ display:flex; align-items:center; gap:.7rem; padding:.75rem; border:1px solid var(--border);
    border-radius:10px; background:#F8FAFC; margin:.4rem 0 .6rem; }}
.avatar {{ width:36px; height:36px; border-radius:50%; background:var(--primary); color:#fff; display:grid;
    place-items:center; font-weight:700; font-size:.9rem; flex:none; }}
.user-box b {{ display:block; font-size:.9rem; color:var(--ink); line-height:1.2; }}
.user-box span {{ font-size:.78rem; color:var(--muted); }}

/* ---------- page header ---------- */
.ph {{ margin-bottom:1.4rem; }}
.ph-eyebrow {{ font-size:.75rem; font-weight:700; letter-spacing:.09em; text-transform:uppercase; color:var(--primary); }}
.ph-title {{ font-size:1.85rem; font-weight:750; color:var(--ink); letter-spacing:-.02em; line-height:1.2; margin:.15rem 0 .25rem; }}
.ph-sub {{ color:var(--muted); font-size:.98rem; }}

/* ---------- cards (any st.container whose key starts with "card") ---------- */
[class*="st-key-card"] {{ background:#FFFFFF; border:1px solid var(--border); border-radius:12px;
    padding:1.1rem 1.25rem 1.2rem; box-shadow:0 1px 2px rgba(15,23,42,.04); }}
.card-title {{ font-size:1.02rem; font-weight:700; color:var(--ink); margin:0; }}
.card-sub {{ font-size:.85rem; color:var(--muted); margin:.1rem 0 .2rem; }}

/* ---------- KPI tiles ---------- */
.kpis {{ display:grid; gap:1rem; margin-bottom:1.1rem; }}
.kpi {{ background:#fff; border:1px solid var(--border); border-radius:12px; padding:1rem 1.15rem;
    box-shadow:0 1px 2px rgba(15,23,42,.04); }}
.kpi .l {{ font-size:.78rem; font-weight:600; color:var(--muted); text-transform:uppercase; letter-spacing:.05em; }}
.kpi .v {{ font-size:1.65rem; font-weight:750; color:var(--ink); margin-top:.25rem; line-height:1.15; }}
.kpi .h {{ font-size:.8rem; color:var(--muted); margin-top:.15rem; }}

/* ---------- notes, badges, steps ---------- */
.note {{ border-radius:10px; padding:.75rem 1rem; font-size:.9rem; line-height:1.5; border:1px solid; }}
.note-info {{ background:#EFF6FF; border-color:#CFE0F5; color:#1E3A5F; }}
.note-warn {{ background:#FFFBEB; border-color:#F5E1A4; color:#713F12; }}
.note-ok {{ background:#F0FDF4; border-color:#BBE5C8; color:#14532D; }}
.level {{ display:inline-block; padding:.3rem .85rem; border-radius:999px; color:#fff; font-weight:700;
    font-size:.85rem; letter-spacing:.04em; }}
.chip {{ display:inline-block; padding:.15rem .6rem; border-radius:999px; background:#F1F5F9; color:#334155;
    font-size:.78rem; font-weight:600; margin:0 .3rem .3rem 0; }}
.steps {{ display:grid; gap:.75rem; }}
.step {{ border:1px solid var(--border); border-radius:10px; padding:.85rem .9rem; background:#F8FAFC; }}
.step .n {{ width:26px; height:26px; border-radius:50%; background:var(--primary); color:#fff; display:grid;
    place-items:center; font-size:.8rem; font-weight:700; margin-bottom:.45rem; }}
.step b {{ display:block; color:var(--ink); font-size:.9rem; }}
.step span {{ color:var(--muted); font-size:.8rem; line-height:1.4; display:block; margin-top:.15rem; }}
.facts {{ width:100%; border-collapse:collapse; font-size:.9rem; border:none !important; margin:.3rem 0 0; }}
.facts tr, .facts td {{ border:none !important; background:transparent !important; }}
.facts td {{ padding:.5rem .5rem .5rem 0 !important; border-bottom:1px solid #EEF2F6 !important; vertical-align:top; }}
.facts td:first-child {{ color:var(--muted); width:38%; }}
.facts td:last-child {{ color:var(--ink); font-weight:500; }}
.empty {{ text-align:center; color:var(--muted); padding:2rem 1rem; font-size:.92rem; }}
.empty b {{ display:block; color:var(--ink); font-size:1rem; margin-bottom:.2rem; }}
.foot {{ text-align:center; color:#94A3B8; font-size:.78rem; margin-top:2.5rem; }}

/* ---------- widgets ---------- */
.stButton button, .stDownloadButton button, .stFormSubmitButton button {{ border-radius:8px; font-weight:600; }}
[data-testid="stForm"] {{ border:none; padding:0; }}
[data-testid="stPageLink"] a {{ border:1px solid var(--border); border-radius:10px; padding:.55rem .8rem; background:#fff; }}
[data-testid="stPageLink"] a:hover {{ border-color:var(--primary); background:#F5F9FE; }}
button[data-baseweb="tab"] p {{ font-weight:600; }}
</style>
"""


def apply_style():
    st.markdown(CSS, unsafe_allow_html=True)


def page_header(eyebrow, title, subtitle=""):
    st.markdown(f'<div class="ph"><div class="ph-eyebrow">{eyebrow}</div><div class="ph-title">{title}</div>'
                f'<div class="ph-sub">{subtitle}</div></div>', unsafe_allow_html=True)


@contextmanager
def card(key, title=None, subtitle=None):
    """White rounded panel. Usage:  with ui.card("card_trend", "Risk trend"): ..."""
    with st.container(key=key):
        if title:
            st.markdown(f'<div class="card-title">{title}</div>'
                        + (f'<div class="card-sub">{subtitle}</div>' if subtitle else ""), unsafe_allow_html=True)
        yield


def kpis(items):
    """items: list of (label, value, hint)."""
    tiles = "".join(f'<div class="kpi"><div class="l">{l}</div><div class="v">{v}</div>'
                    f'<div class="h">{h or "&nbsp;"}</div></div>' for l, v, h in items)
    st.markdown(f'<div class="kpis" style="grid-template-columns:repeat({len(items)},1fr)">{tiles}</div>',
                unsafe_allow_html=True)


def note(text, tone="info"):
    st.markdown(f'<div class="note note-{tone}">{text}</div>', unsafe_allow_html=True)


def level_badge(level):
    return f'<span class="level" style="background:{LEVEL_COLOR[level]}">{level} RISK</span>'


def steps(items):
    """items: list of (title, text) shown as numbered boxes in one row."""
    cells = "".join(f'<div class="step"><div class="n">{i}</div><b>{t}</b><span>{d}</span></div>'
                    for i, (t, d) in enumerate(items, 1))
    st.markdown(f'<div class="steps" style="grid-template-columns:repeat({len(items)},1fr)">{cells}</div>',
                unsafe_allow_html=True)


def facts(rows):
    body = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in rows)
    st.markdown(f'<table class="facts">{body}</table>', unsafe_allow_html=True)


def empty(title, text):
    st.markdown(f'<div class="empty"><b>{title}</b>{text}</div>', unsafe_allow_html=True)


def disclaimer():
    note("<b>Screening aid only.</b> DiaScreen is an academic project and does not diagnose diabetes. "
         "Only a blood test (fasting glucose or HbA1c) can confirm it — please consult a doctor.", "warn")


def footer():
    st.markdown('<div class="foot">DiaScreen · AI-based early diabetes risk screening · '
                'Air University, Aerospace &amp; Aviation Campus, Kamra</div>', unsafe_allow_html=True)


def logo_b64():
    return base64.b64encode(config.LOGO.read_bytes()).decode() if config.LOGO.exists() else ""


# ---------------------------------------------------------------- charts
def style(fig, height=300, legend=False):
    fig.update_layout(height=height, margin=dict(l=8, r=8, t=8, b=8), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", showlegend=legend,
                      font=dict(family="Segoe UI, Inter, system-ui, sans-serif", size=12, color="#334155"),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title_text=""))
    fig.update_xaxes(gridcolor="#EEF2F6", zerolinecolor="#E2E8F0", linecolor="#E2E8F0")
    fig.update_yaxes(gridcolor="#EEF2F6", zerolinecolor="#E2E8F0", linecolor="#E2E8F0")
    return fig


def show(fig, key):
    st.plotly_chart(fig, key=key, config=PLOT_CONFIG, width="stretch")


def gauge(p, level, height=220):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=round(p * 100),
        number={"suffix": "%", "font": {"size": 40, "color": INK}},
        gauge={"shape": "angular", "axis": {"range": [0, 100], "tickwidth": 0, "tickcolor": "#fff",
                                            "tickvals": [0, 35, 65, 100], "tickfont": {"size": 10, "color": MUTED}},
               "bar": {"color": LEVEL_COLOR[level], "thickness": 0.28},
               "bgcolor": "#fff", "borderwidth": 0,
               "steps": [{"range": [0, 35], "color": "#DCFCE7"}, {"range": [35, 65], "color": "#FEF3C7"},
                         {"range": [65, 100], "color": "#FEE2E2"}]}))
    fig.update_layout(height=height, margin=dict(l=24, r=24, t=16, b=0), paper_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Segoe UI, Inter, system-ui, sans-serif"))
    return fig

# equal-height cards when they sit side by side, bigger sidebar logo
CSS = CSS.replace("</style>", """
[data-testid="stHorizontalBlock"] { align-items: stretch !important; }
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] { height: 100%; }
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:only-child,
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:only-child > [class*="st-key-card"] { height: 100%; }
img[data-testid="stSidebarLogo"] { height: 46px !important; width: auto !important; max-width: 230px; }
</style>""")
