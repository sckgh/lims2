"""Integration tests for sample management API (JTBD-08).

Tests cover the full sample lifecycle: creation, listing, retrieval,
status updates, chain-of-custody events, and 404 handling.
"""

import uuid

import pytest
from httpx import AsyncClient


async def get_auth_headers(client: AsyncClient) -> dict[str, str]:
    """Register a test user and return auth headers."""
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


def _sample_payload(**overrides) -> dict:
    """Build a sample creation payload with sensible defaults."""
    data = {
        "sample_id": f"S-{uuid.uuid4().hex[:8]}",
        "description": "Water quality sample",
        "customer_name": "Acme Corp",
        "storage_location": "Fridge A",
    }
    data.update(overrides)
    return data


async def test_create_sample(client: AsyncClient):
    """Creating a sample returns 201 with sample data."""
    headers = await get_auth_headers(client)
    payload = _sample_payload()
    resp = await client.post("/api/v1/samples/", json=payload, headers=headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["sample_id"] == payload["sample_id"]
    assert data["status"] == "registered"
    assert data["customer_name"] == "Acme Corp"


async def test_list_samples(client: AsyncClient):
    """Listing samples returns the created sample."""
    headers = await get_auth_headers(client)
    payload = _sample_payload()
    await client.post("/api/v1/samples/", json=payload, headers=headers)

    resp = await client.get("/api/v1/samples/", headers=headers)
    assert resp.status_code == 200
    samples = resp.json()
    assert len(samples) >= 1
    assert any(s["sample_id"] == payload["sample_id"] for s in samples)


async def test_get_sample_by_id(client: AsyncClient):
    """Retrieving a sample by UUID returns 200."""
    headers = await get_auth_headers(client)
    payload = _sample_payload()
    create_resp = await client.post("/api/v1/samples/", json=payload, headers=headers)
    sample_id = create_resp.json()["id"]

    resp = await client.get(f"/api/v1/samples/{sample_id}", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["id"] == sample_id


async def test_update_sample_status(client: AsyncClient):
    """Updating a sample status via PATCH returns 200."""
    headers = await get_auth_headers(client)
    payload = _sample_payload()
    create_resp = await client.post("/api/v1/samples/", json=payload, headers=headers)
    sample_id = create_resp.json()["id"]

    resp = await client.patch(
        f"/api/v1/samples/{sample_id}",
        json={"status": "in_testing"},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "in_testing"


async def test_add_chain_of_custody_event(client: AsyncClient):
    """Adding a chain-of-custody event returns 201."""
    headers = await get_auth_headers(client)
    payload = _sample_payload()
    create_resp = await client.post("/api/v1/samples/", json=payload, headers=headers)
    sample_id = create_resp.json()["id"]

    # Get current user id for to_person_id
    me_resp = await client.get("/api/v1/auth/me", headers=headers)
    user_id = me_resp.json()["id"]

    coc_payload = {
        "to_person_id": user_id,
        "action": "transferred",
        "location": "Lab B",
    }
    resp = await client.post(
        f"/api/v1/samples/{sample_id}/chain-of-custody",
        json=coc_payload,
        headers=headers,
    )
    assert resp.status_code == 201
    assert resp.json()["action"] == "transferred"


async def test_get_chain_of_custody(client: AsyncClient):
    """Chain-of-custody events are returned in chronological order."""
    headers = await get_auth_headers(client)
    payload = _sample_payload()
    create_resp = await client.post("/api/v1/samples/", json=payload, headers=headers)
    sample_id = create_resp.json()["id"]

    me_resp = await client.get("/api/v1/auth/me", headers=headers)
    user_id = me_resp.json()["id"]

    # Add a second event
    await client.post(
        f"/api/v1/samples/{sample_id}/chain-of-custody",
        json={"to_person_id": user_id, "action": "stored", "location": "Cold Room"},
        headers=headers,
    )

    resp = await client.get(
        f"/api/v1/samples/{sample_id}/chain-of-custody", headers=headers
    )
    assert resp.status_code == 200
    events = resp.json()
    # Initial "received" event + the "stored" event
    assert len(events) >= 2
    assert events[0]["action"] == "received"


async def test_get_nonexistent_sample_returns_404(client: AsyncClient):
    """Requesting a non-existent sample returns 404."""
    headers = await get_auth_headers(client)
    fake_id = str(uuid.uuid4())
    resp = await client.get(f"/api/v1/samples/{fake_id}", headers=headers)
    assert resp.status_code == 404


async def test_samples_require_auth(client: AsyncClient):
    """Sample endpoints return 401 without authentication."""
    resp = await client.get("/api/v1/samples/")
    assert resp.status_code == 401
