"""Integration tests for the audit trail API (JTBD-09).

Tests verify that operations produce audit events, that filtering by
resource_type and resource_id works, and that the chain integrity
endpoint returns a valid result.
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


async def test_audit_trail_has_events(client: AsyncClient):
    """Creating and updating a sample produces audit trail events."""
    headers = await get_auth_headers(client)

    # Create a sample to generate audit events
    sample_payload = {
        "sample_id": f"S-{uuid.uuid4().hex[:8]}",
        "description": "Audit test sample",
        "customer_name": "Audit Corp",
        "storage_location": "Shelf 1",
    }
    create_resp = await client.post(
        "/api/v1/samples/", json=sample_payload, headers=headers
    )
    sample_id = create_resp.json()["id"]

    # Update the sample
    await client.patch(
        f"/api/v1/samples/{sample_id}",
        json={"status": "in_testing"},
        headers=headers,
    )

    # Query audit trail
    resp = await client.get("/api/v1/audit/", headers=headers)
    assert resp.status_code == 200
    events = resp.json()
    assert len(events) >= 1


async def test_audit_filter_by_resource_type(client: AsyncClient):
    """Filtering audit trail by resource_type returns matching events."""
    headers = await get_auth_headers(client)

    sample_payload = {
        "sample_id": f"S-{uuid.uuid4().hex[:8]}",
        "description": "Filter test sample",
        "customer_name": "Filter Corp",
    }
    await client.post("/api/v1/samples/", json=sample_payload, headers=headers)

    resp = await client.get(
        "/api/v1/audit/", params={"resource_type": "sample"}, headers=headers
    )
    assert resp.status_code == 200
    events = resp.json()
    assert all(e["resource_type"] == "sample" for e in events)


async def test_audit_filter_by_resource_id(client: AsyncClient):
    """Filtering audit trail by resource_id returns only that resource's events."""
    headers = await get_auth_headers(client)

    sample_payload = {
        "sample_id": f"S-{uuid.uuid4().hex[:8]}",
        "description": "Specific audit sample",
        "customer_name": "Specific Corp",
    }
    create_resp = await client.post(
        "/api/v1/samples/", json=sample_payload, headers=headers
    )
    sample_id = create_resp.json()["id"]

    resp = await client.get(
        "/api/v1/audit/",
        params={"resource_type": "sample", "resource_id": sample_id},
        headers=headers,
    )
    assert resp.status_code == 200
    events = resp.json()
    assert all(e["resource_id"] == sample_id for e in events)


async def test_verify_chain_integrity(client: AsyncClient):
    """The chain integrity endpoint returns a valid response structure."""
    headers = await get_auth_headers(client)

    # Create some activity to build the hash chain
    await client.post(
        "/api/v1/samples/",
        json={
            "sample_id": f"S-{uuid.uuid4().hex[:8]}",
            "description": "Chain test",
            "customer_name": "Chain Corp",
        },
        headers=headers,
    )

    resp = await client.get("/api/v1/audit/verify-integrity", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "chain_valid" in data
    assert "events_checked" in data
    assert isinstance(data["chain_valid"], bool)
