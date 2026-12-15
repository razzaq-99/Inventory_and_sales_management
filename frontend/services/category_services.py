from typing import Any

from services.api_client import request


def list_categories() -> list[dict[str, Any]]:
    return request("GET", "/categories")


def create_category(data: dict[str, Any]) -> dict[str, Any]:
    return request("POST", "/categories", data=data)


def update_category(category_id: int, data: dict[str, Any]) -> dict[str, Any]:
    return request("PUT", f"/categories/{category_id}", data=data)


def delete_category(category_id: int) -> Any:
    return request("DELETE", f"/categories/{category_id}")
