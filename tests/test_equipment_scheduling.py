"""Integration tests for equipment scheduling and quarantine API.

Tests cover calibration scheduling endpoints (overdue, upcoming, scan)
and equipment quarantine functionality.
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


def _equipment_payload(**overrides) -> dict:
    """Build an equipment creation payload with sensible defaults."""
    data = {
        "equipment_id": f"EQ-{uuid.uuid4().hex[:8]}",
        "name": "Analytical Balance",
        "manufacturer": "Mettler Toledo",
        "model": "XPE205",
        "serial_number": f"SN-{uuid.uuid4().hex[:6]}",
        "equipment_type": "balance",
        "location": "Lab A",
        "calibration_interval_years": 1,
    }
    data.update(overrides)
    return data


async def _create_equipment(client: AsyncClient, headers: dict, **overrides) -> dict:
    """Helper to create equipment and return the response JSON."""
    payload = _equipment_payload(**overrides)
    resp = await client.post("/api/v1/equipment/", json=payload, headers=headers)
    assert resp.status_code == 201
    return resp.json()


async def test_overdue_calibrations_empty_initially(client: AsyncClient):
    """Overdue calibrations returns empty list when no equipment exists."""
    headers = await get_auth_headers(client)
    resp = await client.get("/api/v1/equipment/scheduling/overdue", headers=headers)
    assert resp.status_code == 200
    assert resp.json() == []


async def test_upcoming_calibrations_empty_initially(client: AsyncClient):
    """Upcoming calibrations returns empty list when no equipment exists."""
    headers = await get_auth_headers(client)
    resp = await client.get("/api/v1/equipment/scheduling/upcoming", headers=headers)
    assert resp.status_code == 200
    assert resp.json() == []


async def test_scan_calibration_status(client: AsyncClient):
    """Scanning calibration status returns an update count."""
    headers = await get_auth_headers(client)
    resp = await client.post("/api/v1/equipment/scheduling/scan", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "updated_count" in data
    assert isinstance(data["updated_count"], int)


async def test_quarantine_equipment(client: AsyncClient):
    """Quarantining equipment sets its status to quarantined."""
    headers = await get_auth_headers(client)
    eq = await _create_equipment(client, headers)

    resp = await client.post(
        f"/api/v1/equipment/{eq['id']}/quarantine",
        params={"reason": "Failed routine check"},
        headers=headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "quarantined"


async def test_quarantine_nonexistent_equipment_returns_404(client: AsyncClient):
    """Quarantining non-existent equipment returns 404."""
    headers = await get_auth_headers(client)
    fake_id = str(uuid.uuid4())
    resp = await client.post(
        f"/api/v1/equipment/{fake_id}/quarantine",
        params={"reason": "Test reason"},
        headers=headers,
    )
    assert resp.status_code == 404
