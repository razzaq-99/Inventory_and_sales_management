import streamlit as st

from components.page_style import load_page_css
from components.service_ui import call_service, show_message
from services import auth_services


def render_register() -> None:
    load_page_css(__file__)
    with st.container(key="auth-register-heading"):
        st.subheader("Create your shop account")
    with st.form("register_form"):
        name = st.text_input("Name", key="register_name")
        email = st.text_input("Email", key="register_email")
        password = st.text_input(
            "Password (at least 6 characters)", type="password", key="register_password"
        )
        confirm = st.text_input(
            "Confirm password", type="password", key="register_confirm"
        )
        submitted = st.form_submit_button(
            "Create account", type="primary", width="stretch"
        )

    if submitted:
        if not name.strip() or not email.strip() or not password:
            show_message("Complete all fields.", "error")
        elif len(password) < 6:
            show_message("Password must contain at least 6 characters.", "error")
        elif password != confirm:
            show_message("Passwords do not match.", "error")
        else:
            succeeded, _ = call_service(
                auth_services.signup,
                {"name": name.strip(), "email": email.strip(), "password": password},
            )
            if succeeded:
                show_message("Account created. You can now log in.", "success")
