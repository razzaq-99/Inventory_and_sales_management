from datetime import date
from typing import Any

from services.api_client import request


def list_sales(
    *, product_id: int | None = None, sale_date: date | None = None
) -> list[dict[str, Any]]:
    params = {}
    if product_id is not None:
        params["product_id"] = product_id
    if sale_date:
        params["date"] = sale_date.isoformat()
    return request("GET", "/sales", params=params or None)


def create_sale(data: dict[str, Any]) -> dict[str, Any]:
    return request("POST", "/sales", data=data)
