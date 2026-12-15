from typing import Any

from services.api_client import request


def signup(data: dict[str, Any]) -> dict[str, Any]:
    return request("POST", "/auth/signup", data=data, authenticated=False)


def login(data: dict[str, Any]) -> dict[str, Any]:
    return request("POST", "/auth/login", data=data, authenticated=False)


def get_profile() -> dict[str, Any]:
    return request("GET", "/auth/me")


def change_password(data: dict[str, Any]) -> dict[str, Any]:
    return request(
        "PUT",
        "/auth/password",
        data=data,
    )
