import streamlit as st

from components.cards import records_table
from components.header import render_header
from components.page_style import load_page_css
from components.service_ui import (
    call_service,
    display_name,
    display_product,
    show_message,
)
from services import category_services, product_services, supply_services


def _show_product_table(products, categories, suppliers) -> None:
    category_names = {item["id"]: item["name"] for item in categories}
    supplier_names = {item["id"]: item["name"] for item in suppliers}
    display = [
        {
            "ID": item["id"],
            "Name": item["name"],
            "SKU": item["sku"],
            "Selling price": item["selling_price"],
            "Cost price": item["cost_price"],
            "Quantity": item["quantity"],
            "Reorder level": item["reorder_level"],
            "Category": category_names.get(item["category_id"], "Unknown"),
            "Supplier": supplier_names.get(item["supplier_id"], "Unknown"),
        }
        for item in products
    ]
    records_table(display)


def render() -> None:
    load_page_css(__file__)
    render_header(
        "Products",
        "Manage your catalog. Stock quantities are changed only through stock movements and sales.",
    )
    feedback = st.session_state.pop("product_form_feedback", None)
    if feedback:
        show_message(feedback["message"], feedback["kind"])

    category_ok, categories = call_service(category_services.list_categories)
    supplier_ok, suppliers = call_service(supply_services.list_suppliers)
    if not category_ok or not supplier_ok:
        return

    if st.session_state.pop("clear_add_product_form", False):
        st.session_state["new_product_name"] = ""
        st.session_state["new_product_sku"] = ""
        st.session_state["new_product_selling_price"] = 0.0
        st.session_state["new_product_cost_price"] = 0.0
        st.session_state["new_product_reorder_level"] = 0
        st.session_state["new_product_category"] = categories[0]
        st.session_state["new_product_supplier"] = suppliers[0]

    search_col, category_col, supplier_col = st.columns([2, 1, 1])
    search = search_col.text_input("Search by product name or SKU")
    category_options = [{"id": None, "name": "All categories"}] + categories
    supplier_options = [{"id": None, "name": "All suppliers"}] + suppliers
    selected_category = category_col.selectbox(
        "Category", category_options, format_func=display_name
    )
    selected_supplier = supplier_col.selectbox(
        "Supplier", supplier_options, format_func=display_name
    )
    low_only = st.checkbox("Show only low-stock products")

    if low_only:
        ok, products = call_service(product_services.list_low_stock)
        if ok and search:
            search_term = search.casefold()
            products = [
                item
                for item in products
                if search_term in item["name"].casefold()
                or search_term in item["sku"].casefold()
            ]
        if ok and selected_category["id"] is not None:
            products = [
                item
                for item in products
                if item["category_id"] == selected_category["id"]
            ]
        if ok and selected_supplier["id"] is not None:
            products = [
                item
                for item in products
                if item["supplier_id"] == selected_supplier["id"]
            ]
    else:
        ok, products = call_service(
            product_services.list_products,
            search=search.strip() or None,
            category_id=selected_category["id"],
            supplier_id=selected_supplier["id"],
        )
    if not ok:
        return

    st.subheader("Product catalog")
    _show_product_table(products, categories, suppliers)

    add_tab, edit_tab, delete_tab = st.tabs(
        ["Add product", "Edit product", "Delete product"]
    )
    with add_tab:
        if categories and suppliers:
            with st.form("add_product_form", clear_on_submit=True):
                name = st.text_input("Name", key="new_product_name")
                sku = st.text_input("SKU", key="new_product_sku")
                selling_price = st.number_input(
                    "Selling price",
                    min_value=0.0,
                    step=0.01,
                    format="%.2f",
                    key="new_product_selling_price",
                )
                cost_price = st.number_input(
                    "Cost price",
                    min_value=0.0,
                    step=0.01,
                    format="%.2f",
                    key="new_product_cost_price",
                )
                reorder_level = st.number_input(
                    "Reorder level",
                    min_value=0,
                    step=1,
                    key="new_product_reorder_level",
                )
                category = st.selectbox(
                    "Category",
                    categories,
                    format_func=display_name,
                    key="new_product_category",
                )
                supplier = st.selectbox(
                    "Supplier",
                    suppliers,
                    format_func=display_name,
                    key="new_product_supplier",
                )
                submitted = st.form_submit_button("Add product", type="primary")
            if submitted:
                if not name.strip() or not sku.strip():
                    show_message("Product name and SKU are required.", "error")
                else:
                    success, _ = call_service(
                        product_services.create_product,
                        {
                            "name": name.strip(),
                            "sku": sku.strip(),
                            "selling_price": selling_price,
                            "cost_price": cost_price,
                            "reorder_level": int(reorder_level),
                            "category_id": category["id"],
                            "supplier_id": supplier["id"],
                        },
                    )
                    if success:
                        st.session_state["product_form_feedback"] = {
                            "message": "Product added.",
                            "kind": "success",
                        }
                        st.session_state["clear_add_product_form"] = True
                        st.rerun()

    with edit_tab:
        if products:
            products_by_id = {product["id"]: product for product in products}
            selected_product_id = st.selectbox(
                "Choose product to edit",
                list(products_by_id),
                format_func=lambda product_id: display_product(
                    products_by_id[product_id]
                ),
                key="edit_product_choice_id",
            )
            selected = products_by_id[selected_product_id]
            with st.form("edit_product_form"):
                name = st.text_input("Name", value=selected["name"])
                sku = st.text_input("SKU", value=selected["sku"])
                selling_price = st.number_input(
                    "Selling price",
                    min_value=0.0,
                    value=float(selected["selling_price"]),
                    step=0.01,
                    format="%.2f",
                )
                cost_price = st.number_input(
                    "Cost price",
                    min_value=0.0,
                    value=float(selected["cost_price"]),
                    step=0.01,
                    format="%.2f",
                )
                reorder_level = st.number_input(
                    "Reorder level",
                    min_value=0,
                    value=int(selected["reorder_level"]),
                    step=1,
                )
                category_index = next(
                    (
                        index
                        for index, value in enumerate(categories)
                        if value["id"] == selected["category_id"]
                    ),
                    0,
                )
                supplier_index = next(
                    (
                        index
                        for index, value in enumerate(suppliers)
                        if value["id"] == selected["supplier_id"]
                    ),
                    0,
                )
                category = st.selectbox(
                    "Category",
                    categories,
                    index=category_index,
                    format_func=display_name,
                    key="edit_product_category",
                )
                supplier = st.selectbox(
                    "Supplier",
                    suppliers,
                    index=supplier_index,
                    format_func=display_name,
                    key="edit_product_supplier",
                )
                submitted = st.form_submit_button("Save product", type="primary")
            if submitted:
                if not name.strip() or not sku.strip():
                    show_message("Product name and SKU are required.", "error")
                else:
                    success, _ = call_service(
                        product_services.update_product,
                        selected["id"],
                        {
                            "name": name.strip(),
                            "sku": sku.strip(),
                            "selling_price": selling_price,
                            "cost_price": cost_price,
                            "reorder_level": int(reorder_level),
                            "category_id": category["id"],
                            "supplier_id": supplier["id"],
                        },
                    )
                    if success:
                        st.session_state["product_form_feedback"] = {
                            "message": "Product updated.",
                            "kind": "success",
                        }
                        st.rerun()

    with delete_tab:
        if products:
            selected = st.selectbox(
                "Choose product to delete",
                products,
                format_func=display_product,
                key="delete_product_choice",
            )
            if st.button("Delete product"):
                success, _ = call_service(
                    product_services.delete_product, selected["id"]
                )
                if success:
                    show_message("Product deleted.", "success")
                    st.rerun()
