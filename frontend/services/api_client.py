import os
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
API_BASE_URL = (
    os.getenv("BACKEND_CONNECTION", "http://127.0.0.1:8000").rstrip("/") + "/"
)


class ApiError(Exception):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


def request(
    method: str,
    endpoint: str,
    *,
    data: dict[str, Any] | None = None,
    params: dict[str, Any] | None = None,
    authenticated: bool = True,
) -> Any:
    headers = {}
    token = st.session_state.get("token") if authenticated else None
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        response = requests.request(
            method,
            urljoin(API_BASE_URL, endpoint.lstrip("/")),
            json=data,
            params=params,
            headers=headers,
            timeout=15,
        )
    except requests.RequestException as exc:
        raise ApiError(
            f"Could not connect to the backend at {API_BASE_URL}: {exc}"
        ) from exc

    if not response.ok:
        try:
            body = response.json()
            detail = body.get("detail", body)
            if isinstance(detail, list):
                detail = "; ".join(
                    f"{'.'.join(str(part) for part in item.get('loc', []))}: {item.get('msg', 'Invalid value')}"
                    for item in detail
                )
        except ValueError:
            detail = response.text or response.reason
        raise ApiError(str(detail), response.status_code)

    if response.status_code == 204 or not response.content:
        return None
    return response.json()
