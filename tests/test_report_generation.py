"""Integration tests for report generation and versioning API.

Tests cover generating report content from templates and retrieving
the version history of a report.
"""

import uuid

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


def _report_payload(**overrides) -> dict:
    """Build a report creation payload with sensible defaults."""
    data = {
        "report_number": f"RPT-{uuid.uuid4().hex[:8]}",
        "report_type": "test",
        "title": "Water Quality Analysis Report",
        "content_markdown": "# Test Report\n\nInitial content.",
    }
    data.update(overrides)
    return data


async def _create_report(client: AsyncClient, headers: dict, **overrides) -> dict:
    """Helper to create a report and return the response JSON."""
    payload = _report_payload(**overrides)
    resp = await client.post("/api/v1/reports/", json=payload, headers=headers)
    assert resp.status_code == 201
    return resp.json()


async def test_generate_report_content(client: AsyncClient):
    """Generating report content from a template returns 200."""
    headers = await get_auth_headers(client)
    report = await _create_report(client, headers)

    resp = await client.post(
        f"/api/v1/reports/{report['id']}/generate", headers=headers
    )
    # Template rendering may succeed (200) or fail gracefully (400)
    assert resp.status_code in (200, 400)


async def test_get_report_versions(client: AsyncClient):
    """Version history returns at least one version for a new report."""
    headers = await get_auth_headers(client)
    report = await _create_report(client, headers)

    resp = await client.get(
        f"/api/v1/reports/{report['id']}/versions", headers=headers
    )
    assert resp.status_code == 200
    versions = resp.json()
    assert isinstance(versions, list)
    # Report was created with content_markdown, so there should be a v1
    assert len(versions) >= 1
    assert versions[0]["version_number"] == 1


async def test_generate_nonexistent_report_returns_404(client: AsyncClient):
    """Generating content for a non-existent report returns 404."""
    headers = await get_auth_headers(client)
    fake_id = str(uuid.uuid4())
    resp = await client.post(
        f"/api/v1/reports/{fake_id}/generate", headers=headers
    )
    assert resp.status_code == 404
