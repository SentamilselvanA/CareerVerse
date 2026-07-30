"""
tests/test_auth.py
Unit and integration tests for the authentication endpoints.
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from agents.auth.crud import create_user, get_user_by_email
from core.security import hash_password, verify_password, create_access_token, decode_access_token


# ── Security unit tests ────────────────────────────────────────────────────────

def test_password_hash_and_verify():
    """Hashed password must verify correctly and not equal the plain text."""
    hashed = hash_password("Secret123")
    assert verify_password("Secret123", hashed)
    assert not verify_password("wrong", hashed)
    assert hashed != "Secret123"


def test_access_token_round_trip():
    """Encoded token must decode back to the original user_id."""
    token = create_access_token(user_id=42)
    payload = decode_access_token(token)
    assert payload is not None
    assert int(payload["sub"]) == 42
    assert payload["type"] == "access"


def test_invalid_token_returns_none():
    """Tampered or garbage tokens must return None."""
    assert decode_access_token("not.a.token") is None


# ── CRUD unit tests ────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_create_and_fetch_user(db_session: AsyncSession):
    """Created user must be retrievable by email."""
    user = await create_user(db_session, "Alice", "alice@example.com", hash_password("Pass1234"))
    assert user.id is not None
    fetched = await get_user_by_email(db_session, "alice@example.com")
    assert fetched is not None
    assert fetched.full_name == "Alice"


# ── API integration tests ──────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_register_success(client: AsyncClient):
    """POST /auth/register with valid data returns 201 and tokens."""
    resp = await client.post("/auth/register", json={
        "full_name": "Bob Smith",
        "email": "bob@example.com",
        "password": "Secure123",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    """Registering the same email twice returns 409."""
    payload = {"full_name": "Carol", "email": "carol@example.com", "password": "Pass1234"}
    await client.post("/auth/register", json=payload)
    resp = await client.post("/auth/register", json=payload)
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_register_weak_password(client: AsyncClient):
    """Password shorter than 8 chars returns 422."""
    resp = await client.post("/auth/register", json={
        "full_name": "Dave",
        "email": "dave@example.com",
        "password": "short",
    })
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient):
    """Valid credentials return 200 and tokens."""
    await client.post("/auth/register", json={
        "full_name": "Eve", "email": "eve@example.com", "password": "Eve12345",
    })
    resp = await client.post("/auth/login", json={
        "email": "eve@example.com", "password": "Eve12345",
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient):
    """Wrong password returns 401."""
    await client.post("/auth/register", json={
        "full_name": "Frank", "email": "frank@example.com", "password": "Frank123",
    })
    resp = await client.post("/auth/login", json={
        "email": "frank@example.com", "password": "wrongpassword",
    })
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me_requires_auth(client: AsyncClient):
    """GET /auth/me without token returns 403."""
    resp = await client.get("/auth/me")
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_refresh_token(client: AsyncClient):
    """Valid refresh token returns a new token pair."""
    reg = await client.post("/auth/register", json={
        "full_name": "Grace", "email": "grace@example.com", "password": "Grace123",
    })
    refresh = reg.json()["refresh_token"]
    resp = await client.post("/auth/refresh", json={"refresh_token": refresh})
    assert resp.status_code == 200
    assert "access_token" in resp.json()
