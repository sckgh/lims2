"""Integration tests for equipment management API (JTBD-03).

Tests cover equipment registration, listing with filters, calibration
recording, equipment checks (pass and fail), and quarantine behaviour.
"""

import uuid
from datetime import date, timedelta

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


def _equipment_payload(**overrides) -> dict:
    """Build an equipment creation payload with sensible defaults."""
    data = {
        "equipment_id": f"EQ-{uuid.uuid4().hex[:8]}",
        "name": "Analytical Balance",
        "equipment_type": "balance",
        "manufacturer": "Mettler Toledo",
        "model": "XPE205",
        "serial_number": "SN-123456",
        "location": "Lab A",
    }
    data.update(overrides)
    return data


async def test_create_equipment(client: AsyncClient):
    """Creating equipment returns 201 with equipment data."""
    headers = await get_auth_headers(client)
    payload = _equipment_payload()
    resp = await client.post("/api/v1/equipment/", json=payload, headers=headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["equipment_id"] == payload["equipment_id"]
    assert data["status"] == "active"


async def test_list_equipment(client: AsyncClient):
    """Listing equipment returns created items."""
    headers = await get_auth_headers(client)
    payload = _equipment_payload()
    await client.post("/api/v1/equipment/", json=payload, headers=headers)

    resp = await client.get("/api/v1/equipment/", headers=headers)
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) >= 1


async def test_list_equipment_with_type_filter(client: AsyncClient):
    """Filtering equipment by type returns only matching items."""
    headers = await get_auth_headers(client)
    await client.post(
        "/api/v1/equipment/",
        json=_equipment_payload(equipment_type="balance"),
        headers=headers,
    )
    await client.post(
        "/api/v1/equipment/",
        json=_equipment_payload(equipment_type="spectrometer"),
        headers=headers,
    )

    resp = await client.get(
        "/api/v1/equipment/", params={"equipment_type": "balance"}, headers=headers
    )
    assert resp.status_code == 200
    items = resp.json()
    assert all(i["equipment_type"] == "balance" for i in items)


async def test_record_calibration(client: AsyncClient):
    """Recording a passing calibration updates equipment dates and status."""
    headers = await get_auth_headers(client)
    eq_resp = await client.post(
        "/api/v1/equipment/", json=_equipment_payload(), headers=headers
    )
    eq_id = eq_resp.json()["id"]

    today = date.today().isoformat()
    next_due = (date.today() + timedelta(days=365)).isoformat()
    cal_payload = {
        "calibration_date": today,
        "next_due_date": next_due,
        "calibration_type": "in_house",
        "performed_by": "Lab Tech A",
        "result": "pass",
    }
    resp = await client.post(
        f"/api/v1/equipment/{eq_id}/calibrations",
        json=cal_payload,
        headers=headers,
    )
    assert resp.status_code == 201
    assert resp.json()["result"] == "pass"

    # Verify equipment was updated
    eq = await client.get(f"/api/v1/equipment/{eq_id}", headers=headers)
    eq_data = eq.json()
    assert eq_data["last_calibration_date"] == today
    assert eq_data["next_calibration_due"] == next_due
    assert eq_data["status"] == "active"


async def test_record_equipment_check_pass(client: AsyncClient):
    """Recording a passing equipment check returns 201."""
    headers = await get_auth_headers(client)
    eq_resp = await client.post(
        "/api/v1/equipment/", json=_equipment_payload(), headers=headers
    )
    eq_id = eq_resp.json()["id"]

    check_payload = {
        "check_date": date.today().isoformat(),
        "check_type": "single_point",
        "result": "pass",
        "measured_value": "100.001",
        "reference_value": "100.000",
    }
    resp = await client.post(
        f"/api/v1/equipment/{eq_id}/checks",
        json=check_payload,
        headers=headers,
    )
    assert resp.status_code == 201
    assert resp.json()["result"] == "pass"


async def test_record_equipment_check_fail_quarantines(client: AsyncClient):
    """A failed equipment check quarantines the equipment."""
    headers = await get_auth_headers(client)
    eq_resp = await client.post(
        "/api/v1/equipment/", json=_equipment_payload(), headers=headers
    )
    eq_id = eq_resp.json()["id"]

    check_payload = {
        "check_date": date.today().isoformat(),
        "check_type": "single_point",
        "result": "fail",
        "measured_value": "105.000",
        "reference_value": "100.000",
        "deviation": "5.000",
    }
    resp = await client.post(
        f"/api/v1/equipment/{eq_id}/checks",
        json=check_payload,
        headers=headers,
    )
    assert resp.status_code == 201

    eq = await client.get(f"/api/v1/equipment/{eq_id}", headers=headers)
    assert eq.json()["status"] == "quarantined"


async def test_list_calibrations(client: AsyncClient):
    """Listing calibrations for equipment returns recorded calibrations."""
    headers = await get_auth_headers(client)
    eq_resp = await client.post(
        "/api/v1/equipment/", json=_equipment_payload(), headers=headers
    )
    eq_id = eq_resp.json()["id"]

    cal_payload = {
        "calibration_date": date.today().isoformat(),
        "next_due_date": (date.today() + timedelta(days=365)).isoformat(),
        "calibration_type": "external",
        "performed_by": "Cal Lab Inc",
        "certificate_reference": "CERT-001",
        "result": "pass",
    }
    await client.post(
        f"/api/v1/equipment/{eq_id}/calibrations",
        json=cal_payload,
        headers=headers,
    )

    resp = await client.get(
        f"/api/v1/equipment/{eq_id}/calibrations", headers=headers
    )
    assert resp.status_code == 200
    cals = resp.json()
    assert len(cals) >= 1
    assert cals[0]["certificate_reference"] == "CERT-001"


async def test_list_equipment_checks(client: AsyncClient):
    """Listing checks for equipment returns recorded checks."""
    headers = await get_auth_headers(client)
    eq_resp = await client.post(
        "/api/v1/equipment/", json=_equipment_payload(), headers=headers
    )
    eq_id = eq_resp.json()["id"]

    check_payload = {
        "check_date": date.today().isoformat(),
        "check_type": "functional",
        "result": "pass",
    }
    await client.post(
        f"/api/v1/equipment/{eq_id}/checks",
        json=check_payload,
        headers=headers,
    )

    resp = await client.get(f"/api/v1/equipment/{eq_id}/checks", headers=headers)
    assert resp.status_code == 200
    checks = resp.json()
    assert len(checks) >= 1
    assert checks[0]["check_type"] == "functional"
