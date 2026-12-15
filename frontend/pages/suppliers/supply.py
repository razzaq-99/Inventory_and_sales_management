import streamlit as st

from components.cards import records_table
from components.header import render_header
from components.page_style import load_page_css
from components.service_ui import call_service, display_name, show_message
from services import supply_services


def render() -> None:
    load_page_css(__file__)
    render_header("Suppliers")
    ok, suppliers = call_service(supply_services.list_suppliers)
    if not ok:
        return
    records_table(suppliers)

    add_tab, edit_tab, delete_tab = st.tabs(["Add", "Edit", "Delete"])
    with add_tab:
        with st.form("add_supplier_form", clear_on_submit=True):
            name = st.text_input("Name")
            phone = st.text_input("Phone")
            email = st.text_input("Email")
            address = st.text_area("Address")
            submitted = st.form_submit_button("Add supplier", type="primary")
        if submitted:
            if not all(value.strip() for value in (name, phone, email, address)):
                show_message("Complete all supplier fields.", "error")
            else:
                success, _ = call_service(
                    supply_services.create_supplier,
                    {
                        "name": name.strip(),
                        "phone": phone.strip(),
                        "email": email.strip(),
                        "address": address.strip(),
                    },
                )
                if success:
                    show_message("Supplier added.", "success")
                    st.rerun()

    with edit_tab:
        if suppliers:
            selected = st.selectbox(
                "Choose supplier",
                suppliers,
                format_func=display_name,
                key="edit_supplier_choice",
            )
            with st.form("edit_supplier_form"):
                name = st.text_input("Name", value=selected["name"])
                phone = st.text_input("Phone", value=selected["phone"])
                email = st.text_input("Email", value=selected["email"])
                address = st.text_area("Address", value=selected["address"])
                submitted = st.form_submit_button("Save changes", type="primary")
            if submitted:
                if not all(value.strip() for value in (name, phone, email, address)):
                    show_message("Complete all supplier fields.", "error")
                else:
                    success, _ = call_service(
                        supply_services.update_supplier,
                        selected["id"],
                        {
                            "name": name.strip(),
                            "phone": phone.strip(),
                            "email": email.strip(),
                            "address": address.strip(),
                        },
                    )
                    if success:
                        show_message("Supplier updated.", "success")
                        st.rerun()

    with delete_tab:
        if suppliers:
            selected = st.selectbox(
                "Choose supplier to delete",
                suppliers,
                format_func=display_name,
                key="delete_supplier_choice",
            )
            if st.button("Delete supplier"):
                success, _ = call_service(
                    supply_services.delete_supplier, selected["id"]
                )
                if success:
                    show_message("Supplier deleted.", "success")
                    st.rerun()
