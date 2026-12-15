import streamlit as st

PAGES = [
    "Dashboard",
    "Categories",
    "Suppliers",
    "Products",
    "Stock Movements",
    "Sales",
]
PROFILE_PAGE = "My Profile"


def _navigate_to_selected_page() -> None:
    st.session_state.current_page = st.session_state.navigation


def _navigate_to_profile() -> None:
    st.session_state.current_page = PROFILE_PAGE


def render_sidebar(user: dict) -> tuple[str, bool]:
    st.sidebar.title("▦ InventoryX")
    st.sidebar.caption(f"Signed in as {user.get('name', user.get('email', 'Owner'))}")

    requested_page = st.query_params.get("page")
    valid_pages = [*PAGES, PROFILE_PAGE]
    if st.session_state.get("current_page") not in valid_pages:
        st.session_state.current_page = (
            requested_page if requested_page in valid_pages else PAGES[0]
        )
    if st.session_state.get("navigation") not in PAGES:
        current_page = st.session_state.current_page
        st.session_state.navigation = (
            current_page if current_page in PAGES else PAGES[0]
        )

    selected = st.sidebar.radio(
        "Navigation",
        PAGES,
        label_visibility="collapsed",
        key="navigation",
        on_change=_navigate_to_selected_page,
    )
    st.sidebar.divider()
    st.sidebar.button(
        PROFILE_PAGE,
        icon=":material/account_circle:",
        key="sidebar_profile_button",
        type=(
            "primary" if st.session_state.current_page == PROFILE_PAGE else "secondary"
        ),
        on_click=_navigate_to_profile,
        width="stretch",
    )
    page = st.session_state.current_page or selected
    st.query_params["page"] = page
    logout = st.sidebar.button("Log out", width="stretch")
    return page, logout
