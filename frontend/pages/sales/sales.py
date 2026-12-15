import streamlit as st

from components.cards import records_table
from components.header import render_header
from components.page_style import load_page_css
from components.service_ui import (
    call_service,
    display_optional_product,
    display_product_stock,
    show_message,
)
from services import product_services, sale_services


def render() -> None:
    load_page_css(__file__)
    render_header("Sales", "Record sales and review their saved sale-time prices.")
    products_ok, products = call_service(product_services.list_products)
    if not products_ok:
        return

    product_choices = [{"id": None, "name": "All products", "sku": ""}] + products
    filter_col, date_col = st.columns([2, 1])
    selected_product = filter_col.selectbox(
        "Filter by product",
        product_choices,
        format_func=display_optional_product,
    )
    selected_date = date_col.date_input("Filter by date", value=None)
    ok, sales = call_service(
        sale_services.list_sales,
        product_id=selected_product["id"],
        sale_date=selected_date,
    )
    if not ok:
        return

    product_names = {item["id"]: f"{item['name']} ({item['sku']})" for item in products}
    display = [
        {
            "Date/time": item["created_at"],
            "Product": product_names.get(item["product_id"], "Product unavailable"),
            "Quantity": item["quantity"],
            "Sale price": item["unit_price"],
            "Cost price": item["cost_price"],
            "Total": item["total"],
        }
        for item in sales
    ]
    records_table(display)

    st.subheader("Record a sale")
    available_products = [item for item in products if item["quantity"] > 0]
    if not available_products:
        return
    with st.form("record_sale_form", clear_on_submit=True):
        product = st.selectbox(
            "Product",
            available_products,
            format_func=display_product_stock,
        )
        quantity = st.number_input(
            "Quantity", min_value=1, max_value=int(product["quantity"]), step=1
        )
        submitted = st.form_submit_button("Record sale", type="primary")
    if submitted:
        success, _ = call_service(
            sale_services.create_sale,
            {"product_id": product["id"], "quantity": int(quantity)},
        )
        if success:
            show_message(
                "Sale recorded. Stock was reduced and a Sale movement was added.",
                "success",
            )
            st.rerun()
