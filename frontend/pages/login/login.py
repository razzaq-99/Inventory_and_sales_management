import streamlit as st

from components.page_style import load_page_css
from components.service_ui import call_service, show_message
from services import auth_services


def render_login() -> bool:
    load_page_css(__file__)
    with st.container(key="auth-login-heading"):
        st.subheader("Welcome back")
    with st.form("login_form"):
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")
        submitted = st.form_submit_button("Log in", type="primary", width="stretch")

    if submitted:
        if not email.strip() or not password:
            show_message("Enter your email and password.", "error")
            return False
        succeeded, result = call_service(
            auth_services.login,
            {"email": email.strip(), "password": password},
        )
        if succeeded and result:
            st.session_state.token = result["access_token"]
            return True
    return False
