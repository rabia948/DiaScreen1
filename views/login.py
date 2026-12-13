"""Sign-in screen."""
import streamlit as st

from src import auth, ui


def render():
    st.markdown("""<style>
      .block-container { max-width: 440px; padding-top: 7vh; }
      .login-brand { text-align: center; margin-bottom: 1.2rem; }
      .login-brand img { width: 64px; }
      .login-brand div { font-size: 1.6rem; font-weight: 750; color: #0F172A; margin-top: .4rem; letter-spacing: -.02em; }
    </style>""", unsafe_allow_html=True)
    st.markdown(f'<div class="login-brand"><img src="data:image/png;base64,{ui.logo_b64()}"><div>DiaScreen</div></div>',
                unsafe_allow_html=True)

    with ui.card("card_login"):
        tab_in, tab_up = st.tabs(["Sign in", "Create account"])
        with tab_in:
            with st.form("login_form", border=False):
                u = st.text_input("Username", key="login_user")
                p = st.text_input("Password", type="password", key="login_pw")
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
                u2 = st.text_input("Username", key="signup_user")
                p2 = st.text_input("Password", type="password", key="signup_pw")
                ok2 = st.form_submit_button("Create account", type="primary", width="stretch")
            if ok2:
                good, msg = auth.register(u2, name, p2)
                (st.success if good else st.error)(msg)
