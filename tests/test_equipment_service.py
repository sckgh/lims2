"""Tests for EquipmentService domain logic."""

import uuid
from datetime import date, timedelta

import pytest
import pytest_asyncio
from passlib.context import CryptContext

from lims.models.auth import User
from lims.models.equipment import Equipment, EquipmentStatus
from lims.services.equipment_service import EquipmentService

pwd = CryptContext(schemes=["bcrypt"])


async def create_test_user(db, username="equser"):
    """Create and flush a test user."""
    user = User(
        username=username,
        email=f"{username}@test.com",
        hashed_password=pwd.hash("pass"),
        full_name="Eq User",
    )
    db.add(user)
    await db.flush()
    return user


async def create_test_equipment(db, **kwargs):
    """Create and flush test equipment with sensible defaults."""
    defaults = dict(
        equipment_id=f"EQ-{uuid.uuid4().hex[:6]}",
        name="Test Balance",
        equipment_type="balance",
        status=EquipmentStatus.ACTIVE,
    )
    defaults.update(kwargs)
    eq = Equipment(**defaults)
    db.add(eq)
    await db.flush()
    return eq


class TestCalculateBalanceMinimumMass:
    """Tests for the static balance minimum-mass calculation."""

    def test_known_values(self):
        """Formula: (2 * std_dev) / (uncertainty_pct / 100)."""
        result = EquipmentService.calculate_balance_minimum_mass(0.5, 1.0)
        assert result == pytest.approx(100.0)

    def test_smaller_uncertainty_increases_min_mass(self):
        """Halving the allowed uncertainty doubles the minimum mass."""
        result = EquipmentService.calculate_balance_minimum_mass(0.5, 0.5)
        assert result == pytest.approx(200.0)

    def test_zero_uncertainty_raises(self):
        """Zero uncertainty percentage must raise ValueError."""
        with pytest.raises(ValueError, match="positive"):
            EquipmentService.calculate_balance_minimum_mass(0.5, 0.0)


class TestOverdueCalibrations:
    """Tests for overdue-calibration detection."""

    @pytest.mark.asyncio
    async def test_returns_overdue_equipment(self, db_session):
        """Equipment past next_calibration_due appears in overdue list."""
        yesterday = date.today() - timedelta(days=1)
        await create_test_equipment(db_session, next_calibration_due=yesterday)
        svc = EquipmentService(db_session)

        results = await svc.get_overdue_calibrations()

        assert len(results) == 1

    @pytest.mark.asyncio
    async def test_excludes_retired(self, db_session):
        """Retired equipment is excluded from overdue results."""
        yesterday = date.today() - timedelta(days=1)
        await create_test_equipment(
            db_session,
            next_calibration_due=yesterday,
            status=EquipmentStatus.RETIRED,
        )
        svc = EquipmentService(db_session)

        results = await svc.get_overdue_calibrations()

        assert len(results) == 0


class TestUpcomingCalibrations:
    """Tests for upcoming-calibration window queries."""

    @pytest.mark.asyncio
    async def test_returns_equipment_within_window(self, db_session):
        """Equipment due within the window is returned."""
        soon = date.today() + timedelta(days=10)
        await create_test_equipment(db_session, next_calibration_due=soon)
        svc = EquipmentService(db_session)

        results = await svc.get_upcoming_calibrations(days=30)

        assert len(results) == 1

    @pytest.mark.asyncio
    async def test_excludes_equipment_outside_window(self, db_session):
        """Equipment due beyond the window is excluded."""
        far = date.today() + timedelta(days=60)
        await create_test_equipment(db_session, next_calibration_due=far)
        svc = EquipmentService(db_session)

        results = await svc.get_upcoming_calibrations(days=30)

        assert len(results) == 0


class TestUpdateCalibrationStatus:
    """Tests for automated calibration status transitions."""

    @pytest.mark.asyncio
    async def test_active_to_calibration_due(self, db_session):
        """ACTIVE equipment due within 30 days becomes CALIBRATION_DUE."""
        soon = date.today() + timedelta(days=15)
        eq = await create_test_equipment(db_session, next_calibration_due=soon)
        user = await create_test_user(db_session, "cs1")
        svc = EquipmentService(db_session)

        changed = await svc.update_calibration_status(str(user.id), "system")

        assert changed == 1
        assert eq.status == EquipmentStatus.CALIBRATION_DUE

    @pytest.mark.asyncio
    async def test_active_to_calibration_overdue(self, db_session):
        """ACTIVE equipment past due becomes CALIBRATION_OVERDUE."""
        past = date.today() - timedelta(days=5)
        eq = await create_test_equipment(db_session, next_calibration_due=past)
        user = await create_test_user(db_session, "cs2")
        svc = EquipmentService(db_session)

        changed = await svc.update_calibration_status(str(user.id), "system")

        assert changed == 1
        assert eq.status == EquipmentStatus.CALIBRATION_OVERDUE


class TestQuarantineEquipment:
    """Tests for equipment quarantine."""

    @pytest.mark.asyncio
    async def test_quarantine_sets_status(self, db_session):
        """Quarantining equipment sets status to QUARANTINED."""
        eq = await create_test_equipment(db_session)
        user = await create_test_user(db_session, "q1")
        svc = EquipmentService(db_session)

        result = await svc.quarantine_equipment(
            eq.id, "Failed check", str(user.id), "manager"
        )

        assert result.status == EquipmentStatus.QUARANTINED

    @pytest.mark.asyncio
    async def test_quarantine_missing_raises(self, db_session):
        """Quarantining non-existent equipment raises ValueError."""
        svc = EquipmentService(db_session)

        with pytest.raises(ValueError, match="not found"):
            await svc.quarantine_equipment(
                uuid.uuid4(), "reason", "actor", "role"
            )
