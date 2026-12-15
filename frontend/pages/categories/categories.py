import streamlit as st

from components.cards import records_table
from components.header import render_header
from components.page_style import load_page_css
from components.service_ui import call_service, display_name, show_message
from services import category_services


def render() -> None:
    load_page_css(__file__)
    render_header("Categories")
    ok, categories = call_service(category_services.list_categories)
    if not ok:
        return
    st.subheader("Your categories")
    records_table(categories)

    add_tab, edit_tab, delete_tab = st.tabs(["Add", "Edit", "Delete"])
    with add_tab:
        with st.form("add_category_form", clear_on_submit=True):
            name = st.text_input("Name")
            description = st.text_area("Description")
            submitted = st.form_submit_button("Add category", type="primary")
        if submitted:
            if not name.strip():
                show_message("Category name is required.", "error")
            else:
                success, _ = call_service(
                    category_services.create_category,
                    {"name": name.strip(), "description": description.strip()},
                )
                if success:
                    show_message("Category added.", "success")
                    st.rerun()

    with edit_tab:
        if categories:
            selected = st.selectbox(
                "Choose category",
                categories,
                format_func=display_name,
                key="edit_category_choice",
            )
            with st.form("edit_category_form"):
                name = st.text_input("Name", value=selected["name"])
                description = st.text_area(
                    "Description", value=selected.get("description", "")
                )
                submitted = st.form_submit_button("Save changes", type="primary")
            if submitted:
                if not name.strip():
                    show_message("Category name is required.", "error")
                else:
                    success, _ = call_service(
                        category_services.update_category,
                        selected["id"],
                        {"name": name.strip(), "description": description.strip()},
                    )
                    if success:
                        show_message("Category updated.", "success")
                        st.rerun()

    with delete_tab:
        if categories:
            selected = st.selectbox(
                "Choose category to delete",
                categories,
                format_func=display_name,
                key="delete_category_choice",
            )
            if st.button("Delete category", type="secondary"):
                success, _ = call_service(
                    category_services.delete_category, selected["id"]
                )
                if success:
                    show_message("Category deleted.", "success")
                    st.rerun()
