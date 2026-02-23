"""Sample lifecycle management service.

Handles sample registration, status transitions, disposal workflows,
and forensic evidence handling per JTBD-08 and ISO 17025 §7.4.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from lims.logging_config import get_logger
from lims.models.sample import Sample, SampleStatus, ChainOfCustodyEvent
from lims.services.audit_service import AuditService

logger = get_logger(__name__)


class SampleService:
    """Manages sample lifecycle, chain of custody, and disposal.

    Attributes:
        db: Async database session.
        audit: Audit trail service.
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.audit = AuditService(db)

    async def transition_status(
        self, sample_id: uuid.UUID, new_status: SampleStatus, actor_id: str, actor_role: str, reason: str | None = None
    ) -> Sample:
        """Transition a sample to a new lifecycle status.

        Validates allowed transitions and records the change in the audit trail.

        Args:
            sample_id: UUID of the sample.
            new_status: Target status.
            actor_id: ID of the user performing the transition.
            actor_role: Role of the actor.
            reason: Optional reason for the transition.

        Returns:
            The updated Sample.

        Raises:
            ValueError: If the transition is not allowed.
        """
        ALLOWED_TRANSITIONS = {
            SampleStatus.REGISTERED: {SampleStatus.IN_STORAGE, SampleStatus.IN_TESTING, SampleStatus.QUARANTINED},
            SampleStatus.IN_STORAGE: {SampleStatus.IN_TESTING, SampleStatus.RETURNED, SampleStatus.DISPOSED, SampleStatus.QUARANTINED},
            SampleStatus.IN_TESTING: {SampleStatus.TESTING_COMPLETE, SampleStatus.QUARANTINED},
            SampleStatus.TESTING_COMPLETE: {SampleStatus.REPORTED, SampleStatus.IN_TESTING, SampleStatus.QUARANTINED},
            SampleStatus.REPORTED: {SampleStatus.IN_STORAGE, SampleStatus.RETURNED, SampleStatus.DISPOSED},
            SampleStatus.QUARANTINED: {SampleStatus.IN_STORAGE, SampleStatus.IN_TESTING, SampleStatus.DISPOSED},
        }

        result = await self.db.execute(select(Sample).where(Sample.id == sample_id))
        sample = result.scalar_one_or_none()
        if not sample:
            raise ValueError(f"Sample {sample_id} not found")

        allowed = ALLOWED_TRANSITIONS.get(sample.status, set())
        if new_status not in allowed:
            raise ValueError(f"Cannot transition from {sample.status.value} to {new_status.value}")

        previous_status = sample.status.value
        sample.status = new_status

        await self.audit.log_event(
            "sample_status_changed", actor_id, actor_role,
            "sample", str(sample_id), "update",
            previous_value=previous_status, new_value=new_status.value, reason=reason,
        )

        logger.info("sample_status_changed", sample_id=str(sample_id), from_status=previous_status, to_status=new_status.value)
        return sample

    async def dispose_sample(
        self, sample_id: uuid.UUID, method: str, approved_by: uuid.UUID, actor_id: str, actor_role: str
    ) -> Sample:
        """Record sample disposal with approval per JTBD-08-06.

        Args:
            sample_id: UUID of the sample.
            method: Disposal method description.
            approved_by: UUID of the approving user.
            actor_id: ID of the user performing disposal.
            actor_role: Role of the actor.

        Returns:
            The updated Sample.

        Raises:
            ValueError: If sample cannot be disposed in its current state.
        """
        result = await self.db.execute(select(Sample).where(Sample.id == sample_id))
        sample = result.scalar_one_or_none()
        if not sample:
            raise ValueError(f"Sample {sample_id} not found")

        if sample.status in (SampleStatus.DISPOSED, SampleStatus.IN_TESTING):
            raise ValueError(f"Cannot dispose sample in status {sample.status.value}")

        sample.status = SampleStatus.DISPOSED
        sample.disposal_date = datetime.now(timezone.utc)
        sample.disposal_method = method
        sample.disposal_approved_by = approved_by

        # Record chain of custody event
        coc = ChainOfCustodyEvent(
            sample_id=sample_id, from_person_id=approved_by,
            to_person_id=approved_by, action="disposed",
            notes=f"Disposal method: {method}",
        )
        self.db.add(coc)

        await self.audit.log_event(
            "sample_disposed", actor_id, actor_role,
            "sample", str(sample_id), "dispose",
            new_value=method, reason="Sample disposal",
        )

        return sample

    async def get_samples_by_status(self, status: SampleStatus, limit: int = 100) -> list[Sample]:
        """Retrieve samples filtered by lifecycle status.

        Args:
            status: Target status to filter by.
            limit: Maximum number of results.

        Returns:
            List of matching samples.
        """
        result = await self.db.execute(
            select(Sample).where(and_(Sample.status == status, Sample.is_deleted == False))
            .order_by(Sample.created_at.desc()).limit(limit)
        )
        return list(result.scalars().all())

    async def get_forensic_samples(self, case_number: str | None = None) -> list[Sample]:
        """Retrieve forensic samples, optionally filtered by case number.

        Args:
            case_number: Optional case number filter.

        Returns:
            List of forensic samples.
        """
        stmt = select(Sample).where(and_(Sample.is_forensic == True, Sample.is_deleted == False))
        if case_number:
            stmt = stmt.where(Sample.case_number == case_number)
        result = await self.db.execute(stmt.order_by(Sample.created_at.desc()))
        return list(result.scalars().all())
