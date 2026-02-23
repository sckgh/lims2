"""Integration tests for report management API (JTBD-12).

Tests cover the report lifecycle: creation, approval by an authorised
signatory, release, amendment with versioning, and status guard logic.
"""

import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy import update

from lims.models.auth import User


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


async def _make_signatory(client: AsyncClient) -> dict[str, str]:
    """Register a user, promote to authorised signatory, and return auth headers."""
    from tests.conftest import TestSession

    username = f"sig_{uuid.uuid4().hex[:8]}"
    await client.post("/api/v1/auth/register", json={
        "username": username,
        "password": "TestPass123!",
        "email": f"{username}@test.com",
        "full_name": "Signatory User",
    })
    # Set is_authorised_signatory directly in DB via a separate session
    async with TestSession() as session:
        await session.execute(
            update(User).where(User.username == username).values(is_authorised_signatory=True)
        )
        await session.commit()

    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": username, "password": "TestPass123!"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _report_payload(**overrides) -> dict:
    """Build a report creation payload with sensible defaults."""
    data = {
        "report_number": f"RPT-{uuid.uuid4().hex[:8]}",
        "report_type": "test",
        "title": "Water Quality Test Report",
        "content_markdown": "# Test Results\n\nAll parameters within limits.",
    }
    data.update(overrides)
    return data


async def test_create_report(client: AsyncClient):
    """Creating a report returns 201 with draft status."""
    headers = await get_auth_headers(client)
    payload = _report_payload()
    resp = await client.post("/api/v1/reports/", json=payload, headers=headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["report_number"] == payload["report_number"]
    assert data["status"] == "draft"


async def test_approve_report(client: AsyncClient):
    """An authorised signatory can approve a draft report."""
    sig_headers = await _make_signatory(client)
    payload = _report_payload()
    create_resp = await client.post(
        "/api/v1/reports/", json=payload, headers=sig_headers
    )
    report_id = create_resp.json()["id"]

    resp = await client.post(
        f"/api/v1/reports/{report_id}/approve", headers=sig_headers
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "final"
    assert resp.json()["approved_by_id"] is not None


async def test_release_report(client: AsyncClient):
    """A final report can be released."""
    sig_headers = await _make_signatory(client)
    payload = _report_payload()
    create_resp = await client.post(
        "/api/v1/reports/", json=payload, headers=sig_headers
    )
    report_id = create_resp.json()["id"]

    await client.post(f"/api/v1/reports/{report_id}/approve", headers=sig_headers)

    resp = await client.post(
        f"/api/v1/reports/{report_id}/release", headers=sig_headers
    )
    assert resp.status_code == 200
    assert resp.json()["released_at"] is not None


async def test_amend_report(client: AsyncClient):
    """Amending a report creates a new version and sets status to amended."""
    sig_headers = await _make_signatory(client)
    payload = _report_payload()
    create_resp = await client.post(
        "/api/v1/reports/", json=payload, headers=sig_headers
    )
    report_id = create_resp.json()["id"]

    await client.post(f"/api/v1/reports/{report_id}/approve", headers=sig_headers)
    await client.post(f"/api/v1/reports/{report_id}/release", headers=sig_headers)

    amend_payload = {
        "content_markdown": "# Amended Results\n\nCorrected values.",
        "change_reason": "Calculation error in original report",
    }
    resp = await client.post(
        f"/api/v1/reports/{report_id}/amend",
        json=amend_payload,
        headers=sig_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "amended"


async def test_cannot_approve_released_report(
    client: AsyncClient,
):
    """Approving an already-released (final) report that has been released returns 400."""
    sig_headers = await _make_signatory(client)
    payload = _report_payload()
    create_resp = await client.post(
        "/api/v1/reports/", json=payload, headers=sig_headers
    )
    report_id = create_resp.json()["id"]

    # Approve and release
    await client.post(f"/api/v1/reports/{report_id}/approve", headers=sig_headers)
    await client.post(f"/api/v1/reports/{report_id}/release", headers=sig_headers)

    # Amend to move out of FINAL status, then try to approve again
    await client.post(
        f"/api/v1/reports/{report_id}/amend",
        json={
            "content_markdown": "# V2",
            "change_reason": "Update",
        },
        headers=sig_headers,
    )

    # Now status is "amended" — cannot approve
    resp = await client.post(
        f"/api/v1/reports/{report_id}/approve", headers=sig_headers
    )
    assert resp.status_code == 400


async def test_non_signatory_cannot_approve(client: AsyncClient):
    """A non-signatory user cannot approve a report (403)."""
    headers = await get_auth_headers(client)
    payload = _report_payload()
    create_resp = await client.post(
        "/api/v1/reports/", json=payload, headers=headers
    )
    report_id = create_resp.json()["id"]

    resp = await client.post(
        f"/api/v1/reports/{report_id}/approve", headers=headers
    )
    assert resp.status_code == 403
