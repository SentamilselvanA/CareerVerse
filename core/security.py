"""
core/security.py
JWT token creation / verification and bcrypt password hashing.
No FastAPI-specific code here — pure utility functions so they are
testable without spinning up an app.
"""

from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
from jose import JWTError, jwt

from core.config import settings


# ── Password hashing ───────────────────────────────────────────────────────────

def hash_password(plain: str) -> str:
    """Return a bcrypt hash of *plain*.

    Args:
        plain: The raw password string.

    Returns:
        A bcrypt hash string safe to store in the database.
    """
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(plain.encode(), salt).decode()


def verify_password(plain: str, hashed: str) -> bool:
    """Return True if *plain* matches *hashed*.

    Args:
        plain: The raw password to verify.
        hashed: The stored bcrypt hash.

    Returns:
        True if the password matches, False otherwise.
    """
    return bcrypt.checkpw(plain.encode(), hashed.encode())


# ── JWT ────────────────────────────────────────────────────────────────────────

def _create_token(data: dict[str, Any], expires_delta: timedelta) -> str:
    """Internal helper — encode a JWT with an expiry claim.

    Args:
        data: Claims to embed in the token.
        expires_delta: How long until the token expires.

    Returns:
        A signed JWT string.
    """
    payload = data.copy()
    payload["exp"] = datetime.now(timezone.utc) + expires_delta
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def create_access_token(user_id: int) -> str:
    """Create a short-lived access token for *user_id*.

    Args:
        user_id: The authenticated user's primary key.

    Returns:
        A signed JWT access token string.
    """
    return _create_token(
        {"sub": str(user_id), "type": "access"},
        timedelta(minutes=settings.access_token_expire_minutes),
    )


def create_refresh_token(user_id: int) -> str:
    """Create a long-lived refresh token for *user_id*.

    Args:
        user_id: The authenticated user's primary key.

    Returns:
        A signed JWT refresh token string.
    """
    return _create_token(
        {"sub": str(user_id), "type": "refresh"},
        timedelta(days=settings.refresh_token_expire_days),
    )


def decode_access_token(token: str) -> dict[str, Any] | None:
    """Decode and verify a JWT.

    Args:
        token: The raw JWT string from the Authorization header.

    Returns:
        The decoded payload dict, or None if the token is invalid/expired.
    """
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except JWTError:
        return None
