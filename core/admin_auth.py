"""Single-admin session authentication for the private YearLens deployment."""

from __future__ import annotations

import hmac
import os
import time
from collections.abc import Mapping

SESSION_TTL_SECONDS = 8 * 60 * 60
MIN_PASSWORD_LENGTH = 12


def configured_credentials(env: Mapping[str, str] | None = None) -> tuple[str, str]:
    values = env if env is not None else os.environ
    return values.get("ADMIN_USERNAME", "admin"), values.get("ADMIN_PASSWORD", "")


def credentials_ready(env: Mapping[str, str] | None = None) -> bool:
    username, password = configured_credentials(env)
    return bool(username.strip() and len(password) >= MIN_PASSWORD_LENGTH)


def authenticate(username: str, password: str, env: Mapping[str, str] | None = None) -> bool:
    if not credentials_ready(env):
        return False
    expected_user, expected_password = configured_credentials(env)
    return hmac.compare_digest(username.strip(), expected_user) and hmac.compare_digest(
        password, expected_password
    )


def session_valid(session: object, now: float | None = None) -> bool:
    if not isinstance(session, Mapping):
        return False
    login_at = session.get("login_at")
    if not isinstance(login_at, (int, float)):
        return False
    current = time.time() if now is None else now
    age = current - float(login_at)
    return 0 <= age < SESSION_TTL_SECONDS
