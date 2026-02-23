"""Tests for SampleService domain logic."""

import uuid
from datetime import datetime, timezone

import pytest
import pytest_asyncio
from passlib.context import CryptContext
from sqlalchemy import select

from lims.models.auth import User
from lims.models.sample import Sample, SampleStatus, ChainOfCustodyEvent
from lims.services.sample_service import SampleService

pwd = CryptContext(schemes=["bcrypt"])


async def create_test_user(db, username="svcuser"):
    """Create and flush a test user."""
    user = User(
        username=username,
        email=f"{username}@test.com",
        hashed_password=pwd.hash("pass"),
        full_name="Svc User",
    )
    db.add(user)
    await db.flush()
    return user


async def create_test_sample(db, user_id, **kwargs):
    """Create and flush a test sample with sensible defaults."""
    defaults = dict(
        sample_id=f"SMP-{uuid.uuid4().hex[:6]}",
        description="Test sample",
        customer_name="Acme",
        received_by=user_id,
        received_at=datetime.now(timezone.utc),
        status=SampleStatus.REGISTERED,
    )
    defaults.update(kwargs)
    sample = Sample(**defaults)
    db.add(sample)
    await db.flush()
    return sample


class TestTransitionStatus:
    """Tests for allowed and disallowed sample status transitions."""

    @pytest.mark.asyncio
    async def test_registered_to_in_storage(self, db_session):
        """Transition from REGISTERED to IN_STORAGE succeeds."""
        user = await create_test_user(db_session, "t1")
        sample = await create_test_sample(db_session, user.id)
        svc = SampleService(db_session)

        result = await svc.transition_status(
            sample.id, SampleStatus.IN_STORAGE, str(user.id), "analyst"
        )

        assert result.status == SampleStatus.IN_STORAGE

    @pytest.mark.asyncio
    async def test_in_storage_to_in_testing(self, db_session):
        """Transition from IN_STORAGE to IN_TESTING succeeds."""
        user = await create_test_user(db_session, "t2")
        sample = await create_test_sample(
            db_session, user.id, status=SampleStatus.IN_STORAGE
        )
        svc = SampleService(db_session)

        result = await svc.transition_status(
            sample.id, SampleStatus.IN_TESTING, str(user.id), "analyst"
        )

        assert result.status == SampleStatus.IN_TESTING

    @pytest.mark.asyncio
    async def test_in_testing_to_testing_complete(self, db_session):
        """Transition from IN_TESTING to TESTING_COMPLETE succeeds."""
        user = await create_test_user(db_session, "t3")
        sample = await create_test_sample(
            db_session, user.id, status=SampleStatus.IN_TESTING
        )
        svc = SampleService(db_session)

        result = await svc.transition_status(
            sample.id, SampleStatus.TESTING_COMPLETE, str(user.id), "analyst"
        )

        assert result.status == SampleStatus.TESTING_COMPLETE

    @pytest.mark.asyncio
    async def test_disallowed_transition_raises(self, db_session):
        """Transition from REGISTERED directly to DISPOSED raises ValueError."""
        user = await create_test_user(db_session, "t4")
        sample = await create_test_sample(db_session, user.id)
        svc = SampleService(db_session)

        with pytest.raises(ValueError, match="Cannot transition"):
            await svc.transition_status(
                sample.id, SampleStatus.DISPOSED, str(user.id), "analyst"
            )

    @pytest.mark.asyncio
    async def test_disposed_has_no_transitions(self, db_session):
        """A DISPOSED sample cannot transition to any status."""
        user = await create_test_user(db_session, "t5")
        sample = await create_test_sample(
            db_session, user.id, status=SampleStatus.DISPOSED
        )
        svc = SampleService(db_session)

        with pytest.raises(ValueError, match="Cannot transition"):
            await svc.transition_status(
                sample.id, SampleStatus.IN_STORAGE, str(user.id), "analyst"
            )


class TestDisposeSample:
    """Tests for sample disposal workflow."""

    @pytest.mark.asyncio
    async def test_dispose_sets_fields_and_creates_coc(self, db_session):
        """Disposing a sample sets disposal fields and creates a CoC event."""
        user = await create_test_user(db_session, "d1")
        sample = await create_test_sample(
            db_session, user.id, status=SampleStatus.IN_STORAGE
        )
        svc = SampleService(db_session)

        result = await svc.dispose_sample(
            sample.id, "incineration", user.id, str(user.id), "manager"
        )

        assert result.status == SampleStatus.DISPOSED
        assert result.disposal_method == "incineration"
        assert result.disposal_approved_by == user.id
        assert result.disposal_date is not None

        # Verify CoC event was created
        coc_result = await db_session.execute(
            select(ChainOfCustodyEvent).where(
                ChainOfCustodyEvent.sample_id == sample.id,
                ChainOfCustodyEvent.action == "disposed",
            )
        )
        coc = coc_result.scalar_one_or_none()
        assert coc is not None

    @pytest.mark.asyncio
    async def test_dispose_rejects_in_testing(self, db_session):
        """Cannot dispose a sample that is currently IN_TESTING."""
        user = await create_test_user(db_session, "d2")
        sample = await create_test_sample(
            db_session, user.id, status=SampleStatus.IN_TESTING
        )
        svc = SampleService(db_session)

        with pytest.raises(ValueError, match="Cannot dispose"):
            await svc.dispose_sample(
                sample.id, "incineration", user.id, str(user.id), "manager"
            )


class TestGetForensicSamples:
    """Tests for forensic sample filtering."""

    @pytest.mark.asyncio
    async def test_returns_only_forensic_samples(self, db_session):
        """get_forensic_samples returns only samples with is_forensic=True."""
        user = await create_test_user(db_session, "f1")
        await create_test_sample(db_session, user.id, is_forensic=True, case_number="C-001")
        await create_test_sample(db_session, user.id, is_forensic=False)
        svc = SampleService(db_session)

        results = await svc.get_forensic_samples()

        assert len(results) == 1
        assert results[0].is_forensic is True

    @pytest.mark.asyncio
    async def test_filters_by_case_number(self, db_session):
        """get_forensic_samples filters by case_number when provided."""
        user = await create_test_user(db_session, "f2")
        await create_test_sample(db_session, user.id, is_forensic=True, case_number="C-001")
        await create_test_sample(db_session, user.id, is_forensic=True, case_number="C-002")
        svc = SampleService(db_session)

        results = await svc.get_forensic_samples(case_number="C-001")

        assert len(results) == 1
        assert results[0].case_number == "C-001"
