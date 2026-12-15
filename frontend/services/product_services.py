from typing import Any

from services.api_client import request


def list_products(
    *,
    search: str | None = None,
    category_id: int | None = None,
    supplier_id: int | None = None,
) -> list[dict[str, Any]]:
    params = {}
    if search:
        params["search"] = search
    if category_id is not None:
        params["category_id"] = category_id
    if supplier_id is not None:
        params["supplier_id"] = supplier_id
    return request("GET", "/products", params=params or None)


def list_low_stock() -> list[dict[str, Any]]:
    return request("GET", "/products/low-stock")


def create_product(data: dict[str, Any]) -> dict[str, Any]:
    return request("POST", "/products", data=data)


def update_product(product_id: int, data: dict[str, Any]) -> dict[str, Any]:
    return request("PUT", f"/products/{product_id}", data=data)


def delete_product(product_id: int) -> Any:
    return request("DELETE", f"/products/{product_id}")
