"""Integration tests for nonconformance and CAPA management API.

Tests cover the full NC lifecycle: raising, root-cause analysis,
corrective actions, effectiveness verification, closure, and
overdue action queries.
"""

import uuid
from datetime import date, timedelta

import pytest
from httpx import AsyncClient


async def get_auth_headers(client: AsyncClient) -> dict[str, str]:
    """Register a test user and return Bearer auth headers."""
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


def _nc_payload(**overrides) -> dict:
    """Build a nonconformance creation payload with sensible defaults."""
    data = {
        "nc_number": f"NC-{uuid.uuid4().hex[:8]}",
        "title": "Test nonconformance",
        "description": "Equipment out of tolerance during routine check",
        "severity": "major",
        "source": "internal",
    }
    data.update(overrides)
    return data


async def _create_nc(client: AsyncClient, headers: dict, **overrides) -> dict:
    """Helper to create a nonconformance and return the response JSON."""
    payload = _nc_payload(**overrides)
    resp = await client.post("/api/v1/nonconformances/", json=payload, headers=headers)
    assert resp.status_code == 201
    return resp.json()


async def test_raise_nonconformance(client: AsyncClient):
    """Raising a nonconformance returns 201 with NC data."""
    headers = await get_auth_headers(client)
    payload = _nc_payload()
    resp = await client.post("/api/v1/nonconformances/", json=payload, headers=headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["nc_number"] == payload["nc_number"]
    assert data["status"] == "open"
    assert data["severity"] == "major"


async def test_list_nonconformances(client: AsyncClient):
    """Listing nonconformances returns created records."""
    headers = await get_auth_headers(client)
    await _create_nc(client, headers)

    resp = await client.get("/api/v1/nonconformances/", headers=headers)
    assert resp.status_code == 200
    ncs = resp.json()
    assert len(ncs) >= 1


async def test_get_nonconformance_by_id(client: AsyncClient):
    """Retrieving a single NC by UUID returns 200."""
    headers = await get_auth_headers(client)
    nc = await _create_nc(client, headers)

    resp = await client.get(f"/api/v1/nonconformances/{nc['id']}", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["id"] == nc["id"]


async def test_record_root_cause(client: AsyncClient):
    """Recording root cause analysis updates the NC."""
    headers = await get_auth_headers(client)
    nc = await _create_nc(client, headers)

    resp = await client.post(
        f"/api/v1/nonconformances/{nc['id']}/root-cause",
        json={
            "root_cause": "Calibration drift due to temperature variation",
            "impact_assessment": "Three samples may be affected",
        },
        headers=headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["root_cause"] == "Calibration drift due to temperature variation"
    assert data["impact_assessment"] == "Three samples may be affected"


async def test_add_corrective_action(client: AsyncClient):
    """Adding a corrective action returns 201."""
    headers = await get_auth_headers(client)
    nc = await _create_nc(client, headers)

    me_resp = await client.get("/api/v1/auth/me", headers=headers)
    user_id = me_resp.json()["id"]

    resp = await client.post(
        f"/api/v1/nonconformances/{nc['id']}/actions",
        json={
            "action_type": "corrective",
            "description": "Recalibrate equipment and retest affected samples",
            "assigned_to_id": user_id,
            "due_date": str(date.today() + timedelta(days=14)),
        },
        headers=headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["action_type"] == "corrective"
    assert data["effectiveness_verified"] is False


async def test_list_corrective_actions(client: AsyncClient):
    """Listing corrective actions returns actions for the NC."""
    headers = await get_auth_headers(client)
    nc = await _create_nc(client, headers)

    me_resp = await client.get("/api/v1/auth/me", headers=headers)
    user_id = me_resp.json()["id"]

    await client.post(
        f"/api/v1/nonconformances/{nc['id']}/actions",
        json={
            "action_type": "corrective",
            "description": "Recalibrate equipment",
            "assigned_to_id": user_id,
            "due_date": str(date.today() + timedelta(days=14)),
        },
        headers=headers,
    )

    resp = await client.get(
        f"/api/v1/nonconformances/{nc['id']}/actions", headers=headers
    )
    assert resp.status_code == 200
    actions = resp.json()
    assert len(actions) >= 1
    assert actions[0]["action_type"] == "corrective"


async def test_verify_effectiveness(client: AsyncClient):
    """Verifying a corrective action marks it as effective."""
    headers = await get_auth_headers(client)
    nc = await _create_nc(client, headers)

    me_resp = await client.get("/api/v1/auth/me", headers=headers)
    user_id = me_resp.json()["id"]

    action_resp = await client.post(
        f"/api/v1/nonconformances/{nc['id']}/actions",
        json={
            "action_type": "corrective",
            "description": "Recalibrate equipment",
            "assigned_to_id": user_id,
            "due_date": str(date.today() + timedelta(days=14)),
        },
        headers=headers,
    )
    action_id = action_resp.json()["id"]

    resp = await client.post(
        f"/api/v1/nonconformances/actions/{action_id}/verify",
        json={"notes": "Recalibration successful, results within spec", "effective": True},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["effectiveness_verified"] is True


async def test_close_nc_fails_without_verified_actions(client: AsyncClient):
    """Closing an NC with unverified actions returns 400."""
    headers = await get_auth_headers(client)
    nc = await _create_nc(client, headers)

    me_resp = await client.get("/api/v1/auth/me", headers=headers)
    user_id = me_resp.json()["id"]

    # Add action but don't verify
    await client.post(
        f"/api/v1/nonconformances/{nc['id']}/actions",
        json={
            "action_type": "corrective",
            "description": "Recalibrate equipment",
            "assigned_to_id": user_id,
            "due_date": str(date.today() + timedelta(days=14)),
        },
        headers=headers,
    )

    resp = await client.post(
        f"/api/v1/nonconformances/{nc['id']}/close", headers=headers
    )
    assert resp.status_code == 400


async def test_close_nc_succeeds_after_verification(client: AsyncClient):
    """Closing an NC succeeds once all actions are verified."""
    headers = await get_auth_headers(client)
    nc = await _create_nc(client, headers)

    me_resp = await client.get("/api/v1/auth/me", headers=headers)
    user_id = me_resp.json()["id"]

    action_resp = await client.post(
        f"/api/v1/nonconformances/{nc['id']}/actions",
        json={
            "action_type": "corrective",
            "description": "Recalibrate equipment",
            "assigned_to_id": user_id,
            "due_date": str(date.today() + timedelta(days=14)),
        },
        headers=headers,
    )
    action_id = action_resp.json()["id"]

    await client.post(
        f"/api/v1/nonconformances/actions/{action_id}/verify",
        json={"notes": "Verified effective", "effective": True},
        headers=headers,
    )

    resp = await client.post(
        f"/api/v1/nonconformances/{nc['id']}/close", headers=headers
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "closed"


async def test_list_overdue_actions(client: AsyncClient):
    """Overdue actions endpoint returns 200 with a list."""
    headers = await get_auth_headers(client)
    resp = await client.get(
        "/api/v1/nonconformances/overdue-actions", headers=headers
    )
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
