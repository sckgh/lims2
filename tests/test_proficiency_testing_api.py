"""Integration tests for proficiency testing management API.

Tests cover the PT lifecycle: registering rounds, recording results,
listing results, checking scope compliance, and querying unsatisfactory
outcomes.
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


def _pt_round_payload(**overrides) -> dict:
    """Build a PT round creation payload with sensible defaults."""
    data = {
        "round_id": f"PT-{uuid.uuid4().hex[:8]}",
        "provider": "NATA PT Provider",
        "program_name": "Water Quality PT",
        "scope_area": "Chemical Testing",
        "registration_date": str(date.today()),
        "due_date": str(date.today() + timedelta(days=60)),
    }
    data.update(overrides)
    return data


async def _create_round(client: AsyncClient, headers: dict, **overrides) -> dict:
    """Helper to create a PT round and return the response JSON."""
    payload = _pt_round_payload(**overrides)
    resp = await client.post(
        "/api/v1/proficiency-testing/", json=payload, headers=headers
    )
    assert resp.status_code == 201
    return resp.json()


async def test_register_round(client: AsyncClient):
    """Registering a PT round returns 201 with round data."""
    headers = await get_auth_headers(client)
    payload = _pt_round_payload()
    resp = await client.post(
        "/api/v1/proficiency-testing/", json=payload, headers=headers
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["round_id"] == payload["round_id"]
    assert data["provider"] == "NATA PT Provider"
    assert data["scope_area"] == "Chemical Testing"


async def test_list_rounds(client: AsyncClient):
    """Listing PT rounds returns created records."""
    headers = await get_auth_headers(client)
    await _create_round(client, headers)

    resp = await client.get("/api/v1/proficiency-testing/", headers=headers)
    assert resp.status_code == 200
    rounds = resp.json()
    assert len(rounds) >= 1


async def test_get_round_by_id(client: AsyncClient):
    """Retrieving a single PT round by UUID returns 200."""
    headers = await get_auth_headers(client)
    pt_round = await _create_round(client, headers)

    resp = await client.get(
        f"/api/v1/proficiency-testing/{pt_round['id']}", headers=headers
    )
    assert resp.status_code == 200
    assert resp.json()["id"] == pt_round["id"]


async def test_record_result(client: AsyncClient):
    """Recording a PT result returns 201."""
    headers = await get_auth_headers(client)
    pt_round = await _create_round(client, headers)

    resp = await client.post(
        f"/api/v1/proficiency-testing/{pt_round['id']}/results",
        json={
            "parameter": "pH",
            "lab_value": "7.02",
            "lab_uncertainty": "0.05",
            "assigned_value": "7.00",
            "z_score": 0.4,
            "outcome": "satisfactory",
        },
        headers=headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["parameter"] == "pH"
    assert data["outcome"] == "satisfactory"


async def test_list_results(client: AsyncClient):
    """Listing PT results returns results for the round."""
    headers = await get_auth_headers(client)
    pt_round = await _create_round(client, headers)

    await client.post(
        f"/api/v1/proficiency-testing/{pt_round['id']}/results",
        json={
            "parameter": "pH",
            "lab_value": "7.02",
            "z_score": 0.4,
            "outcome": "satisfactory",
        },
        headers=headers,
    )

    resp = await client.get(
        f"/api/v1/proficiency-testing/{pt_round['id']}/results", headers=headers
    )
    assert resp.status_code == 200
    results = resp.json()
    assert len(results) >= 1
    assert results[0]["parameter"] == "pH"


async def test_check_scope_compliance(client: AsyncClient):
    """Scope compliance check returns 200 with a list."""
    headers = await get_auth_headers(client)
    resp = await client.get(
        "/api/v1/proficiency-testing/compliance/check", headers=headers
    )
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


async def test_list_unsatisfactory_results(client: AsyncClient):
    """Unsatisfactory results endpoint returns 200 with a list."""
    headers = await get_auth_headers(client)
    resp = await client.get(
        "/api/v1/proficiency-testing/results/unsatisfactory", headers=headers
    )
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
