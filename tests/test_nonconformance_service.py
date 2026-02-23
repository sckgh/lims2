"""Tests for NonconformanceService domain logic."""

import uuid
from datetime import date, timedelta

import pytest
import pytest_asyncio
from passlib.context import CryptContext

from lims.models.auth import User
from lims.models.nonconformance import (
    Nonconformance,
    NonconformanceStatus,
    NonconformanceSeverity,
    CorrectiveAction,
)
from lims.services.nonconformance_service import NonconformanceService

pwd = CryptContext(schemes=["bcrypt"])


async def create_test_user(db, username="ncuser"):
    """Create and flush a test user."""
    user = User(
        username=username,
        email=f"{username}@test.com",
        hashed_password=pwd.hash("pass"),
        full_name="NC User",
    )
    db.add(user)
    await db.flush()
    return user


class TestRaiseNonconformance:
    """Tests for raising a nonconformance record."""

    @pytest.mark.asyncio
    async def test_creates_nc_record(self, db_session):
        """raise_nonconformance creates a new NC with OPEN status."""
        user = await create_test_user(db_session, "nc1")
        svc = NonconformanceService(db_session)

        nc = await svc.raise_nonconformance(
            nc_number="NC-001",
            title="Test failure",
            description="A test failed",
            severity=NonconformanceSeverity.MAJOR,
            source="internal",
            raised_by_id=user.id,
        )

        assert nc.id is not None
        assert nc.nc_number == "NC-001"
        assert nc.status == NonconformanceStatus.OPEN
        assert nc.severity == NonconformanceSeverity.MAJOR


class TestRecordRootCause:
    """Tests for recording root cause analysis."""

    @pytest.mark.asyncio
    async def test_updates_nc(self, db_session):
        """record_root_cause sets root_cause, impact_assessment and status."""
        user = await create_test_user(db_session, "nc2")
        svc = NonconformanceService(db_session)
        nc = await svc.raise_nonconformance(
            "NC-002", "Issue", "Desc", NonconformanceSeverity.MINOR,
            "audit", user.id,
        )

        updated = await svc.record_root_cause(
            nc.id, "Human error", "Low impact", str(user.id), "analyst"
        )

        assert updated.root_cause == "Human error"
        assert updated.impact_assessment == "Low impact"
        assert updated.status == NonconformanceStatus.INVESTIGATING


class TestAddCorrectiveAction:
    """Tests for adding corrective actions."""

    @pytest.mark.asyncio
    async def test_links_ca_to_nc_and_updates_status(self, db_session):
        """add_corrective_action creates a CA and sets NC to CORRECTIVE_ACTION."""
        user = await create_test_user(db_session, "nc3")
        svc = NonconformanceService(db_session)
        nc = await svc.raise_nonconformance(
            "NC-003", "Issue", "Desc", NonconformanceSeverity.MAJOR,
            "internal", user.id,
        )

        ca = await svc.add_corrective_action(
            nc.id, "corrective", "Retrain staff",
            user.id, date.today() + timedelta(days=30),
            str(user.id), "manager",
        )

        assert ca.nonconformance_id == nc.id
        assert ca.description == "Retrain staff"

        # Re-fetch NC to confirm status change
        refreshed = await db_session.get(Nonconformance, nc.id)
        assert refreshed.status == NonconformanceStatus.CORRECTIVE_ACTION


class TestCloseNonconformance:
    """Tests for closing a nonconformance."""

    @pytest.mark.asyncio
    async def test_fails_with_unverified_actions(self, db_session):
        """close_nonconformance raises ValueError if actions are not verified."""
        user = await create_test_user(db_session, "nc4")
        svc = NonconformanceService(db_session)
        nc = await svc.raise_nonconformance(
            "NC-004", "Issue", "Desc", NonconformanceSeverity.MINOR,
            "internal", user.id,
        )
        await svc.add_corrective_action(
            nc.id, "corrective", "Fix it",
            user.id, date.today() + timedelta(days=7),
            str(user.id), "manager",
        )
        # Refresh NC so corrective_actions relationship is loaded
        await db_session.refresh(nc, ["corrective_actions"])

        with pytest.raises(ValueError, match="not yet verified"):
            await svc.close_nonconformance(nc.id, str(user.id), "manager")

    @pytest.mark.asyncio
    async def test_succeeds_after_verification(self, db_session):
        """close_nonconformance succeeds when all actions are verified."""
        user = await create_test_user(db_session, "nc5")
        svc = NonconformanceService(db_session)
        nc = await svc.raise_nonconformance(
            "NC-005", "Issue", "Desc", NonconformanceSeverity.MINOR,
            "internal", user.id,
        )
        ca = await svc.add_corrective_action(
            nc.id, "corrective", "Fix it",
            user.id, date.today() + timedelta(days=7),
            str(user.id), "manager",
        )

        await svc.verify_effectiveness(
            ca.id, "Confirmed effective", True, str(user.id), "manager"
        )
        # Refresh NC so corrective_actions are current
        await db_session.refresh(nc, ["corrective_actions"])

        closed = await svc.close_nonconformance(nc.id, str(user.id), "manager")

        assert closed.status == NonconformanceStatus.CLOSED
        assert closed.closed_date is not None


class TestGetOpenNonconformances:
    """Tests for retrieving open nonconformances."""

    @pytest.mark.asyncio
    async def test_returns_open_ncs(self, db_session):
        """get_open_nonconformances returns NCs not in CLOSED status."""
        user = await create_test_user(db_session, "nc6")
        svc = NonconformanceService(db_session)
        await svc.raise_nonconformance(
            "NC-006", "Open issue", "Desc", NonconformanceSeverity.MINOR,
            "internal", user.id,
        )

        results = await svc.get_open_nonconformances()

        assert len(results) >= 1
        assert all(nc.status != NonconformanceStatus.CLOSED for nc in results)
