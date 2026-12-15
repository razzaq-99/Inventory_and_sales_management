from collections.abc import Callable
from html import escape
from typing import Any, Literal

import streamlit as st

from services.api_client import ApiError


def show_message(message: str, kind: Literal["success", "error", "warning"]) -> None:
    st.markdown(
        f'<p class="feedback-message feedback-{kind}">{escape(message)}</p>',
        unsafe_allow_html=True,
    )


def call_service(
    function: Callable[..., Any], *args: Any, **kwargs: Any
) -> tuple[bool, Any]:
    try:
        return True, function(*args, **kwargs)
    except ApiError as error:
        show_message(str(error), "error")
        return False, None


def display_name(item: dict[str, Any]) -> str:
    return item["name"]


def display_product(item: dict[str, Any]) -> str:
    return f"{item['name']} ({item['sku']})"


def display_optional_product(item: dict[str, Any]) -> str:
    if item["id"] is None:
        return item["name"]
    return display_product(item)


def display_product_stock(item: dict[str, Any]) -> str:
    return f"{display_product(item)} — {item['quantity']} in stock"


def display_current_stock(item: dict[str, Any]) -> str:
    return f"{display_product(item)} — current stock: {item['quantity']}"
