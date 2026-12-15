from typing import Any

from services.api_client import request


def list_suppliers() -> list[dict[str, Any]]:
    return request("GET", "/suppliers")


def create_supplier(data: dict[str, Any]) -> dict[str, Any]:
    return request("POST", "/suppliers", data=data)


def update_supplier(supplier_id: int, data: dict[str, Any]) -> dict[str, Any]:
    return request("PUT", f"/suppliers/{supplier_id}", data=data)


def delete_supplier(supplier_id: int) -> Any:
    return request("DELETE", f"/suppliers/{supplier_id}")
