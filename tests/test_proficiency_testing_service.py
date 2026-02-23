"""Tests for ProficiencyTestingService domain logic."""

import uuid
from datetime import date, timedelta

import pytest
import pytest_asyncio
from passlib.context import CryptContext

from lims.models.auth import User
from lims.models.proficiency_testing import (
    ProficiencyTestRound,
    PTStatus,
    ProficiencyTestResult,
    PTOutcome,
)
from lims.services.proficiency_testing_service import ProficiencyTestingService

pwd = CryptContext(schemes=["bcrypt"])


async def create_test_user(db, username="ptuser"):
    """Create and flush a test user."""
    user = User(
        username=username,
        email=f"{username}@test.com",
        hashed_password=pwd.hash("pass"),
        full_name="PT User",
    )
    db.add(user)
    await db.flush()
    return user


class TestRegisterRound:
    """Tests for PT round registration."""

    @pytest.mark.asyncio
    async def test_creates_pt_round(self, db_session):
        """register_round creates a new PT round with REGISTERED status."""
        svc = ProficiencyTestingService(db_session)

        pt_round = await svc.register_round(
            round_id="PT-2024-001",
            provider="NATA",
            program_name="Water Chemistry",
            scope_area="Chemical Testing",
            registration_date=date.today(),
        )

        assert pt_round.id is not None
        assert pt_round.round_id == "PT-2024-001"
        assert pt_round.status == PTStatus.REGISTERED
        assert pt_round.scope_area == "Chemical Testing"


class TestRecordResult:
    """Tests for recording PT results."""

    @pytest.mark.asyncio
    async def test_creates_result_with_z_score(self, db_session):
        """record_result stores result with z-score and outcome."""
        svc = ProficiencyTestingService(db_session)
        pt_round = await svc.register_round(
            "PT-R-001", "NATA", "Metals", "Chemical Testing",
            date.today(),
        )

        result = await svc.record_result(
            round_uuid=pt_round.id,
            parameter="Lead",
            lab_value="0.045",
            z_score=0.8,
            outcome=PTOutcome.SATISFACTORY,
        )

        assert result.parameter == "Lead"
        assert result.lab_value == "0.045"
        assert result.z_score == pytest.approx(0.8)
        assert result.outcome == PTOutcome.SATISFACTORY

    @pytest.mark.asyncio
    async def test_unsatisfactory_outcome_logs_warning(self, db_session, capsys):
        """An UNSATISFACTORY outcome triggers a warning log entry."""
        svc = ProficiencyTestingService(db_session)
        pt_round = await svc.register_round(
            "PT-R-002", "NATA", "Metals", "Chemical Testing",
            date.today(),
        )

        await svc.record_result(
            round_uuid=pt_round.id,
            parameter="Cadmium",
            lab_value="0.12",
            z_score=3.5,
            outcome=PTOutcome.UNSATISFACTORY,
        )

        captured = capsys.readouterr()
        assert "pt_unsatisfactory_result" in captured.out


class TestCheckScopeCompliance:
    """Tests for NATA PT scope compliance checking."""

    @pytest.mark.asyncio
    async def test_recent_participation_is_compliant(self, db_session):
        """A scope area with participation within 2 years is compliant."""
        svc = ProficiencyTestingService(db_session)
        await svc.register_round(
            "PT-C-001", "NATA", "Program",
            "Chemical Testing", date.today() - timedelta(days=100),
        )

        compliance = await svc.check_scope_compliance()

        assert len(compliance) == 1
        assert compliance[0]["scope_area"] == "Chemical Testing"
        assert compliance[0]["is_compliant"] is True

    @pytest.mark.asyncio
    async def test_old_participation_is_noncompliant(self, db_session):
        """A scope area with no participation for over 2 years is non-compliant."""
        svc = ProficiencyTestingService(db_session)
        await svc.register_round(
            "PT-C-002", "NATA", "Program",
            "Microbiology", date.today() - timedelta(days=800),
        )

        compliance = await svc.check_scope_compliance()

        micro = [c for c in compliance if c["scope_area"] == "Microbiology"]
        assert len(micro) == 1
        assert micro[0]["is_compliant"] is False
