from datetime import datetime, timezone
from uuid import uuid4

import jwt
import streamlit as st
from streamlit_cookies_controller import CookieController

AUTH_COOKIE_NAME = "inventory_access_token"
SERVER_INSTANCE_COOKIE_NAME = "inventory_server_instance"
COOKIE_CONTROLLER_KEY = "inventory_auth_cookies"


@st.cache_resource
def get_server_instance_id() -> str:
    return uuid4().hex


def persist_auth_token(
    cookie_controller: CookieController,
    token: str,
    server_instance_id: str,
) -> None:
    claims = jwt.decode(token, options={"verify_signature": False, "verify_exp": False})
    expires_at = datetime.fromtimestamp(int(claims["exp"]), timezone.utc)
    max_age = (expires_at - datetime.now(timezone.utc)).total_seconds()
    cookie_controller.set(AUTH_COOKIE_NAME, token, expires=expires_at, max_age=max_age)
    cookie_controller.set(
        SERVER_INSTANCE_COOKIE_NAME,
        server_instance_id,
        expires=expires_at,
        max_age=max_age,
    )


def clear_auth_token(cookie_controller: CookieController) -> None:
    for name in (AUTH_COOKIE_NAME, SERVER_INSTANCE_COOKIE_NAME):
        if cookie_controller.get(name) is not None:
            cookie_controller.remove(name)
        else:
            cookie_controller.set(name, "", max_age=0)
