"""Sign-in screen: brand panel on the left, sign-in / create-account card on the right."""
import streamlit as st

from src import auth, ui

CHECK = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" '
         'stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>')

POINTS = [
    ("Quick screening", "Age, weight, blood pressure and family history. No lab test needed."),
    ("What-if simulator", "See how losing weight or lowering blood pressure changes your risk."),
    ("PDF report", "Take a one-page summary of your result to your doctor."),
]

STYLE = """<style>
  .block-container { max-width: 1060px; padding-top: 7vh; }
  [data-testid="stHorizontalBlock"] { align-items: stretch !important; }

  .hero { height: 100%; min-height: 620px; box-sizing: border-box; border-radius: 18px; padding: 2.4rem 2.4rem 2rem;
          color: #fff; display: flex; flex-direction: column; position: relative; overflow: hidden;
          background: radial-gradient(120% 90% at 100% 0%, #2B9AF3 0%, rgba(43,154,243,0) 55%),
                      linear-gradient(150deg, #0F6CBD 0%, #0A3F73 100%);
          box-shadow: 0 18px 40px -18px rgba(10,63,115,.55); }
  .hero::after { content: ""; position: absolute; right: -90px; bottom: -90px; width: 300px; height: 300px;
                 border-radius: 50%; border: 46px solid rgba(255,255,255,.06); }
  .hero-brand { display: flex; align-items: center; gap: .7rem; }
  .hero-brand img { width: 46px; height: 46px; border-radius: 12px; box-shadow: 0 0 0 2px rgba(255,255,255,.35); }
  .hero-brand span { font-size: 1.35rem; font-weight: 750; letter-spacing: -.02em; }
  .hero h1 { color: #fff !important; font-size: 2.05rem !important; font-weight: 750 !important; line-height: 1.18 !important;
             letter-spacing: -.025em; margin: 1.9rem 0 .7rem !important; padding: 0 !important; }
  .hero p.lead { color: rgba(255,255,255,.82); font-size: 1rem; line-height: 1.55; margin: 0 0 1.5rem; max-width: 30rem; }
  .hero-points { display: grid; gap: .95rem; margin-bottom: 1.6rem; }
  .hero-point { display: flex; gap: .8rem; align-items: flex-start; }
  .hero-point i { flex: none; width: 30px; height: 30px; border-radius: 9px; display: grid; place-items: center;
                  background: rgba(255,255,255,.14); color: #fff; }
  .hero-point b { display: block; font-size: .95rem; }
  .hero-point span { display: block; font-size: .85rem; color: rgba(255,255,255,.75); line-height: 1.45; margin-top: .1rem; }
  .hero-foot { margin-top: auto; padding-top: 1.6rem; font-size: .78rem; color: rgba(255,255,255,.6);
               border-top: 1px solid rgba(255,255,255,.14); position: relative; z-index: 1; }

  .st-key-card_login { height: 100%; min-height: 620px; border-radius: 18px !important; padding: 2.1rem 2.2rem !important;
                       box-shadow: 0 18px 40px -24px rgba(15,23,42,.25) !important; }
  .login-head { margin-bottom: .6rem; }
  .login-head div { font-size: 1.45rem; font-weight: 750; color: #0F172A; letter-spacing: -.02em; }
  .login-head span { font-size: .9rem; color: #64748B; }
  .st-key-card_login [data-baseweb="tab-list"] { gap: .25rem; background: #F1F5F9; padding: 4px; border-radius: 10px; }
  .st-key-card_login button[data-baseweb="tab"] { flex: 1; justify-content: center; border-radius: 8px; padding: .45rem 0; }
  .st-key-card_login button[data-baseweb="tab"][aria-selected="true"] { background: #fff; box-shadow: 0 1px 3px rgba(15,23,42,.12); }
  .st-key-card_login [data-baseweb="tab-highlight"], .st-key-card_login [data-baseweb="tab-border"] { display: none; }
  .st-key-card_login .stTextInput input { padding: .65rem .8rem; }
  .st-key-card_login .stFormSubmitButton button { padding: .65rem 0; margin-top: .4rem; }
  .login-note { font-size: .78rem; color: #94A3B8; text-align: center; margin-top: 1rem; }

  @media (max-width: 900px) { .hero, .st-key-card_login { min-height: 0; } .hero h1 { margin-top: 1.6rem !important; } }
</style>"""


def _hero():
    points = "".join(f'<div class="hero-point"><i>{CHECK}</i><div><b>{t}</b><span>{d}</span></div></div>'
                     for t, d in POINTS)
    st.markdown(f"""<div class="hero">
      <div class="hero-brand"><img src="data:image/png;base64,{ui.logo_b64()}" alt=""><span>DiaScreen</span></div>
      <h1>Find out early if you should be tested for diabetes.</h1>
      <p class="lead">A machine-learning screening tool trained on 768 patient records. It estimates your risk in under a minute.</p>
      <div class="hero-points">{points}</div>
      <div class="hero-foot">Screening aid only. It does not replace a blood test or a doctor's diagnosis.</div>
    </div>""", unsafe_allow_html=True)


def _sign_in():
    with st.form("login_form", border=False):
        u = st.text_input("Username", key="login_user", placeholder="your username")
        p = st.text_input("Password", type="password", key="login_pw", placeholder="••••••••")
        ok = st.form_submit_button("Sign in", type="primary", width="stretch")
    if ok:
        found = auth.login(u, p)
        if found:
            st.session_state.user = found
            st.rerun()
        st.error("Wrong username or password.")


def _sign_up():
    with st.form("signup_form", border=False):
        name = st.text_input("Full name", placeholder="e.g. Rida Khan")
        u2 = st.text_input("Username", key="signup_user", placeholder="3–20 letters, numbers, _ or .")
        c1, c2 = st.columns(2)
        p2 = c1.text_input("Password", type="password", key="signup_pw", placeholder="min. 6 characters")
        p3 = c2.text_input("Confirm password", type="password", key="signup_pw2")
        ok2 = st.form_submit_button("Create account", type="primary", width="stretch")
    if ok2:
        if p2 != p3:
            st.error("The two passwords do not match.")
            return
        good, msg = auth.register(u2, name, p2)
        if not good:
            st.error(msg)
            return
        st.session_state.user = auth.login(u2, p2)  # sign the new user straight in
        st.rerun()


def render():
    st.markdown(STYLE, unsafe_allow_html=True)
    left, right = st.columns([1.1, 1], gap="large")
    with left:
        _hero()
    with right:
        with ui.card("card_login"):
            st.markdown('<div class="login-head"><div>Welcome</div>'
                        '<span>Sign in to continue, or create a free account.</span></div>', unsafe_allow_html=True)
            tab_in, tab_up = st.tabs(["Sign in", "Create account"])
            with tab_in:
                _sign_in()
            with tab_up:
                _sign_up()
            st.markdown('<div class="login-note">Your password is stored only as a salted hash on this computer.</div>',
                        unsafe_allow_html=True)
