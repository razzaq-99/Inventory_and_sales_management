from datetime import date
from typing import Any

from services.api_client import request


def list_movements(
    *,
    product_id: int | None = None,
    movement_type: str | None = None,
    movement_date: date | None = None,
) -> list[dict[str, Any]]:
    params = {}
    if product_id is not None:
        params["product_id"] = product_id
    if movement_type:
        params["movement_type"] = movement_type
    if movement_date:
        params["date"] = movement_date.isoformat()
    return request("GET", "/stock-movements", params=params or None)


def create_movement(data: dict[str, Any]) -> dict[str, Any]:
    return request("POST", "/stock-movements", data=data)
