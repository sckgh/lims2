"""Integration tests for the authentication and authorization API.

Tests cover user registration, login with OAuth2 form data, token-based
access to protected endpoints, and duplicate username validation.
"""

import uuid

import pytest
from httpx import AsyncClient


async def get_auth_headers(client: AsyncClient) -> dict[str, str]:
    """Register a test user and return auth headers.

    Args:
        client: Async HTTP test client.

    Returns:
        Dict with Authorization bearer header.
    """
    username = f"test_{uuid.uuid4().hex[:8]}"
    await client.post("/api/v1/auth/register", json={
        "username": username,
        "password": "TestPass123!",
        "email": f"{username}@test.com",
        "full_name": "Test User",
    })
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": username, "password": "TestPass123!"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def test_register_user(client: AsyncClient):
    """Registering a new user returns 201 with user data."""
    username = f"reg_{uuid.uuid4().hex[:8]}"
    resp = await client.post("/api/v1/auth/register", json={
        "username": username,
        "password": "TestPass123!",
        "email": f"{username}@test.com",
        "full_name": "Reg User",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["username"] == username
    assert data["full_name"] == "Reg User"
    assert data["is_active"] is True


async def test_login_returns_token(client: AsyncClient):
    """Logging in with valid credentials returns an access token."""
    username = f"login_{uuid.uuid4().hex[:8]}"
    await client.post("/api/v1/auth/register", json={
        "username": username,
        "password": "TestPass123!",
        "email": f"{username}@test.com",
        "full_name": "Login User",
    })
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": username, "password": "TestPass123!"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


async def test_get_me_with_token(client: AsyncClient):
    """Accessing /me with a valid token returns current user profile."""
    headers = await get_auth_headers(client)
    resp = await client.get("/api/v1/auth/me", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "username" in data
    assert data["is_active"] is True


async def test_get_me_without_token(client: AsyncClient):
    """Accessing /me without a token returns 401."""
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code == 401


async def test_duplicate_username_returns_400(client: AsyncClient):
    """Registering with an existing username returns 400."""
    username = f"dup_{uuid.uuid4().hex[:8]}"
    payload = {
        "username": username,
        "password": "TestPass123!",
        "email": f"{username}@test.com",
        "full_name": "First User",
    }
    resp1 = await client.post("/api/v1/auth/register", json=payload)
    assert resp1.status_code == 201

    payload["email"] = f"{username}_2@test.com"
    resp2 = await client.post("/api/v1/auth/register", json=payload)
    assert resp2.status_code == 400
    assert "already registered" in resp2.json()["detail"].lower()
