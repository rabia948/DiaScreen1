"""Sign-in / create-account screen (shown before the main app)."""
import streamlit as st

from src import auth, ui


def render():
    st.markdown("""<style>
      .block-container { max-width: 1040px; padding-top: 4.5rem; }
      .brand-panel { background: linear-gradient(150deg, #0B4F8A 0%, #0F6CBD 55%, #2B8AD8 100%); color: #fff;
          border-radius: 16px; padding: 2.2rem 2.2rem 2rem; height: 100%; min-height: 470px; display: flex;
          flex-direction: column; }
      .brand-panel img { width: 74px; background: #fff; border-radius: 14px; padding: 6px; }
      .brand-panel h1 { color: #fff; font-size: 2.1rem; margin: 1.1rem 0 .3rem; padding: 0; letter-spacing: -.02em; }
      .brand-panel p { color: #DCEBFA; font-size: 1rem; margin: 0 0 1.4rem; }
      .brand-panel ul { list-style: none; padding: 0; margin: 0; }
      .brand-panel li { padding: .55rem 0; border-top: 1px solid rgba(255,255,255,.16); font-size: .93rem; color: #F1F7FE; }
      .brand-panel li b { color: #fff; }
      .brand-panel .uni { margin-top: auto; font-size: .8rem; color: #BFD9F3; padding-top: 1.2rem; }
    </style>""", unsafe_allow_html=True)

    left, right = st.columns([1.05, 1], gap="large")
    with left:
        st.markdown(f"""<div class="brand-panel">
            <img src="data:image/png;base64,{ui.logo_b64()}">
            <h1>DiaScreen</h1>
            <p>Know your diabetes risk early — before it becomes serious.</p>
            <ul>
              <li><b>Quick screening</b> · no blood test needed, 2 minutes</li>
              <li><b>Detailed mode</b> · uses your lab report for a sharper estimate</li>
              <li><b>Clear next step</b> · personal advice and a PDF report</li>
            </ul>
            <div class="uni">Air University, Aerospace &amp; Aviation Campus, Kamra<br>
            Department of Computer Science · AI semester project</div>
        </div>""", unsafe_allow_html=True)

    with right:
        with ui.card("card_login"):
            st.markdown('<div class="ph-title" style="font-size:1.45rem">Welcome</div>'
                        '<div class="ph-sub" style="margin-bottom:.6rem">Sign in or create a free account.</div>',
                        unsafe_allow_html=True)
            tab_in, tab_up = st.tabs(["Sign in", "Create account"])
            with tab_in:
                with st.form("login_form", border=False):
                    u = st.text_input("Username", placeholder="e.g. ayesha")
                    p = st.text_input("Password", type="password")
                    ok = st.form_submit_button("Sign in", type="primary", width="stretch")
                if ok:
                    found = auth.login(u, p)
                    if found:
                        st.session_state.user = found
                        st.rerun()
                    st.error("Wrong username or password.")
            with tab_up:
                with st.form("signup_form", border=False):
                    name = st.text_input("Full name")
                    u2 = st.text_input("Choose a username", placeholder="3–20 letters or numbers")
                    p2 = st.text_input("Choose a password", type="password", placeholder="at least 6 characters")
                    ok2 = st.form_submit_button("Create account", type="primary", width="stretch")
                if ok2:
                    good, msg = auth.register(u2, name, p2)
                    (st.success if good else st.error)(msg)
        st.write("")
        ui.disclaimer()
