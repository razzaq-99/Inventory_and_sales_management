from typing import Any

from services.api_client import request


def get_dashboard() -> dict[str, Any]:
    return request("GET", "/reports/dashboard")
