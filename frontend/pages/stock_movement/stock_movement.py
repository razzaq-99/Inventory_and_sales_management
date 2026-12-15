import streamlit as st

from components.cards import records_table
from components.header import render_header
from components.page_style import load_page_css
from components.service_ui import (
    call_service,
    display_current_stock,
    display_optional_product,
    show_message,
)
from services import product_services, stock_movement_services


def render() -> None:
    load_page_css(__file__)
    render_header(
        "Stock movements", "Every stock change is permanently recorded with its reason."
    )
    products_ok, products = call_service(product_services.list_products)
    if not products_ok:
        return

    product_choices = [{"id": None, "name": "All products", "sku": ""}] + products
    filter_col, type_col, date_col = st.columns([2, 1, 1])
    selected_product = filter_col.selectbox(
        "Filter by product",
        product_choices,
        format_func=display_optional_product,
    )
    selected_type = type_col.selectbox("Filter by type", ["All", "IN", "OUT", "ADJUST"])
    selected_date = date_col.date_input("Filter by date", value=None)

    ok, movements = call_service(
        stock_movement_services.list_movements,
        product_id=selected_product["id"],
        movement_type=None if selected_type == "All" else selected_type,
        movement_date=selected_date,
    )
    if not ok:
        return

    product_names = {item["id"]: f"{item['name']} ({item['sku']})" for item in products}
    display = [
        {
            "Date/time": item["created_at"],
            "Product": product_names.get(item["product_id"], "Product unavailable"),
            "Type": item["movement_type"],
            "Change": item["quantity"],
            "Stock after": item["stock_after"],
            "Note": item["note"],
        }
        for item in movements
    ]
    records_table(display)

    st.subheader("Record a stock movement")
    if not products:
        return
    product = st.selectbox(
        "Product",
        products,
        format_func=display_current_stock,
        key="movement_product",
    )
    movement_type = st.radio(
        "Movement type",
        ["IN", "OUT", "ADJUST"],
        horizontal=True,
        format_func={
            "IN": "IN · received",
            "OUT": "OUT · removed",
            "ADJUST": "ADJUST · count correction",
        }.get,
        key="movement_type",
    )
    current_quantity = int(product["quantity"])
    if movement_type == "IN":
        reasons = ["Supplier delivery", "Customer return", "Other incoming stock"]
    elif movement_type == "OUT":
        reasons = ["Damaged", "Expired", "Other stock removal"]
    else:
        reasons = ["Physical count correction"]

    with st.form("stock_movement_form", clear_on_submit=True):
        if movement_type == "ADJUST":
            physical_count = st.number_input(
                "Actual physical count",
                min_value=0,
                value=current_quantity,
                step=1,
            )
            quantity = int(physical_count) - current_quantity
            st.caption(f"Adjustment to record: {quantity:+d}")
        else:
            quantity = st.number_input("Quantity", min_value=1, step=1)
        reason = st.selectbox("Reason", reasons)
        extra_note = ""
        if reason.startswith("Other"):
            extra_note = st.text_input("Describe the reason")
        submitted = st.form_submit_button("Record movement", type="primary")
    if submitted:
        if movement_type == "ADJUST" and quantity == 0:
            show_message(
                "The physical count matches the recorded stock, so no adjustment is needed.",
                "warning",
            )
        elif reason.startswith("Other") and not extra_note.strip():
            show_message("Describe the reason for this movement.", "error")
        else:
            note = f"{reason}: {extra_note.strip()}" if extra_note.strip() else reason
            success, _ = call_service(
                stock_movement_services.create_movement,
                {
                    "product_id": product["id"],
                    "movement_type": movement_type,
                    "quantity": int(quantity),
                    "note": note,
                },
            )
            if success:
                show_message("Stock movement recorded.", "success")
                st.rerun()
