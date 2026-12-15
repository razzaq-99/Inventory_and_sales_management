import streamlit as st
from streamlit_cookies_controller import CookieController

from components.auth_session import (
    AUTH_COOKIE_NAME,
    COOKIE_CONTROLLER_KEY,
    SERVER_INSTANCE_COOKIE_NAME,
    clear_auth_token,
    get_server_instance_id,
    persist_auth_token,
)
from components.page_style import load_global_css
from components.service_ui import show_message
from components.sidebar import render_sidebar
from pages.categories.categories import render as render_categories
from pages.dashboard.dashboard import render as render_dashboard
from pages.login.login import render_login
from pages.products.products import render as render_products
from pages.profile.profile import render as render_profile
from pages.register.register import render_register
from pages.sales.sales import render as render_sales
from pages.stock_movement.stock_movement import render as render_stock_movements
from pages.suppliers.supply import render as render_suppliers
from services.api_client import ApiError
from services.auth_services import get_profile

st.set_page_config(
    page_title="Inventory and Sales Tracker", page_icon="📦", layout="wide"
)
load_global_css()
cookie_controller = CookieController(key=COOKIE_CONTROLLER_KEY)
server_instance_id = get_server_instance_id()

st.session_state.setdefault("token", None)
st.session_state.setdefault("user", None)

if not st.session_state.token and not st.session_state.get(
    "auth_cookie_cleared", False
):
    request_cookies = st.context.cookies
    cookie_token = request_cookies.get(AUTH_COOKIE_NAME)
    cookie_server_instance = request_cookies.get(SERVER_INSTANCE_COOKIE_NAME)
    if cookie_token and cookie_server_instance != server_instance_id:
        st.session_state.auth_cookie_cleared = True
        clear_auth_token(cookie_controller)
    elif isinstance(cookie_token, str) and cookie_token:
        st.session_state.token = cookie_token

page_renderers = {
    "Dashboard": render_dashboard,
    "Categories": render_categories,
    "Suppliers": render_suppliers,
    "Products": render_products,
    "My Profile": render_profile,
    "Stock Movements": render_stock_movements,
    "Sales": render_sales,
}
main_view = st.empty()


def render_auth_view() -> bool:
    with main_view.container():
        _, auth_column, _ = st.columns([1, 1.1, 1])
        with auth_column:
            st.markdown(
                '<div class="auth-brand"><div class="auth-brand-mark">▦</div>'
                "<h1>InventoryX</h1>"
                "<p>Access your inventory dashboard</p></div>",
                unsafe_allow_html=True,
            )
            auth_view = st.session_state.setdefault("auth_view", "login")
            if auth_view == "register":
                render_register()
                prompt_column, action_column = st.columns([1, 1.4])
                prompt_column.markdown(
                    '<div class="auth-register-question">Already registered?</div>',
                    unsafe_allow_html=True,
                )
                if action_column.button(
                    "Log in",
                    type="tertiary",
                    width="stretch",
                    key="back_to_login",
                ):
                    st.session_state.auth_view = "login"
                    st.rerun()
            else:
                if render_login():
                    return True
                prompt_column, action_column = st.columns([1, 1.4])
                prompt_column.markdown(
                    '<div class="auth-register-question">Not registered yet?</div>',
                    unsafe_allow_html=True,
                )
                if action_column.button(
                    "Create an account",
                    type="tertiary",
                    width="stretch",
                    key="show_register",
                ):
                    st.session_state.auth_view = "register"
                    st.rerun()
    return False


def render_authenticated_view() -> bool:
    with main_view.container():
        page, logout = render_sidebar(st.session_state.user or {})
        if not logout:
            page_renderers[page]()
    return logout


def load_profile() -> bool:
    try:
        st.session_state.user = get_profile()
    except ApiError as error:
        if error.status_code == 401:
            st.session_state.token = None
            st.session_state.user = None
            st.session_state.auth_cookie_cleared = True
            clear_auth_token(cookie_controller)
            return False
        show_message(str(error), "error")
        st.stop()
    return True


if st.session_state.token and not st.session_state.user:
    load_profile()

if st.session_state.token:
    if render_authenticated_view():
        st.session_state.token = None
        st.session_state.user = None
        st.session_state.auth_cookie_cleared = True
        st.session_state.auth_view = "login"
        clear_auth_token(cookie_controller)
        st.rerun()
else:
    if render_auth_view():
        main_view.empty()
        st.session_state.auth_cookie_cleared = False
        persist_auth_token(
            cookie_controller, st.session_state.token, server_instance_id
        )
        if load_profile():
            render_authenticated_view()
        else:
            render_auth_view()
