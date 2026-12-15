import streamlit as st

from components.header import render_header
from components.page_style import load_page_css
from components.service_ui import call_service, show_message
from services import auth_services


def render() -> None:
    load_page_css(__file__)
    render_header("My Profile")
    user = st.session_state.get("user")
    if not user:
        show_message("Your profile is unavailable. Please sign in again.", "error")
        return

    with st.container(border=True, key="profile_details"):
        st.subheader("Account details")
        name_column, email_column = st.columns(2)
        name_column.text_input("Name", value=user.get("name", ""), disabled=True)
        email_column.text_input("Email", value=user.get("email", ""), disabled=True)
        st.caption(f"Account ID: {user.get('id', '')}")

    st.subheader("Change password")
    with st.form("change_password_form", clear_on_submit=True):
        current_password = st.text_input("Current password", type="password")
        new_password = st.text_input("New password", type="password")
        confirm_password = st.text_input("Confirm new password", type="password")
        submitted = st.form_submit_button("Update password", type="primary")

    if submitted:
        if not current_password or not new_password or not confirm_password:
            show_message("Complete all password fields.", "error")
        elif len(new_password) < 6:
            show_message("New password must contain at least 6 characters.", "error")
        elif new_password != confirm_password:
            show_message("New passwords do not match.", "error")
        else:
            success, _ = call_service(
                auth_services.change_password,
                {
                    "current_password": current_password,
                    "new_password": new_password,
                },
            )
            if success:
                show_message("Password updated.", "success")
