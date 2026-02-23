"""Nonconformance and CAPA management service.

Handles the nonconformance lifecycle, corrective action tracking, and
effectiveness verification per JTBD-14-04 and ISO 17025 §7.10.
"""

import uuid
from datetime import datetime, date, timezone

from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from lims.logging_config import get_logger
from lims.models.nonconformance import (
    Nonconformance, NonconformanceStatus, NonconformanceSeverity, CorrectiveAction
)
from lims.services.audit_service import AuditService

logger = get_logger(__name__)


class NonconformanceService:
    """Manages the nonconformance and CAPA lifecycle.

    Attributes:
        db: Async database session.
        audit: Audit trail service.
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.audit = AuditService(db)

    async def raise_nonconformance(
        self, nc_number: str, title: str, description: str,
        severity: NonconformanceSeverity, source: str,
        raised_by_id: uuid.UUID,
        related_sample_id: uuid.UUID | None = None,
        related_equipment_id: uuid.UUID | None = None,
        immediate_action: str | None = None,
    ) -> Nonconformance:
        """Raise a new nonconformance record.

        Args:
            nc_number: Human-readable NC number.
            title: Brief title.
            description: Full description.
            severity: Severity classification.
            source: Origin of the NC.
            raised_by_id: User raising the NC.
            related_sample_id: Optional related sample.
            related_equipment_id: Optional related equipment.
            immediate_action: Any immediate containment action taken.

        Returns:
            The created Nonconformance record.
        """
        nc = Nonconformance(
            nc_number=nc_number, title=title, description=description,
            severity=severity, source=source, raised_by_id=raised_by_id,
            related_sample_id=related_sample_id,
            related_equipment_id=related_equipment_id,
            immediate_action=immediate_action,
        )
        self.db.add(nc)
        await self.db.flush()

        await self.audit.log_event(
            "nonconformance_raised", str(raised_by_id), "user",
            "nonconformance", str(nc.id), "create",
            new_value=f"NC-{nc_number}: {title} ({severity.value})",
        )
        return nc

    async def record_root_cause(
        self, nc_id: uuid.UUID, root_cause: str, impact_assessment: str,
        actor_id: str, actor_role: str
    ) -> Nonconformance:
        """Record root cause analysis for a nonconformance.

        Args:
            nc_id: UUID of the nonconformance.
            root_cause: Root cause analysis text.
            impact_assessment: Impact assessment text.
            actor_id: ID of the user recording the analysis.
            actor_role: Role of the actor.

        Returns:
            The updated Nonconformance.

        Raises:
            ValueError: If NC not found.
        """
        result = await self.db.execute(select(Nonconformance).where(Nonconformance.id == nc_id))
        nc = result.scalar_one_or_none()
        if not nc:
            raise ValueError(f"Nonconformance {nc_id} not found")

        nc.root_cause = root_cause
        nc.impact_assessment = impact_assessment
        nc.status = NonconformanceStatus.INVESTIGATING

        await self.audit.log_event(
            "nonconformance_investigated", actor_id, actor_role,
            "nonconformance", str(nc_id), "update",
            new_value=root_cause, reason="Root cause analysis recorded",
        )
        return nc

    async def add_corrective_action(
        self, nc_id: uuid.UUID, action_type: str, description: str,
        assigned_to_id: uuid.UUID, due_date: date, actor_id: str, actor_role: str
    ) -> CorrectiveAction:
        """Add a corrective or preventive action to a nonconformance.

        Args:
            nc_id: UUID of the parent nonconformance.
            action_type: Type of action (corrective or preventive).
            description: Action description.
            assigned_to_id: User responsible for completing the action.
            due_date: Target completion date.
            actor_id: ID of the user adding the action.
            actor_role: Role of the actor.

        Returns:
            The created CorrectiveAction.
        """
        ca = CorrectiveAction(
            nonconformance_id=nc_id, action_type=action_type,
            description=description, assigned_to_id=assigned_to_id,
            due_date=due_date,
        )
        self.db.add(ca)
        await self.db.flush()

        # Update NC status
        result = await self.db.execute(select(Nonconformance).where(Nonconformance.id == nc_id))
        nc = result.scalar_one_or_none()
        if nc:
            nc.status = NonconformanceStatus.CORRECTIVE_ACTION

        await self.audit.log_event(
            "corrective_action_added", actor_id, actor_role,
            "nonconformance", str(nc_id), "update",
            new_value=f"{action_type}: {description}",
        )
        return ca

    async def verify_effectiveness(
        self, ca_id: uuid.UUID, notes: str, effective: bool,
        actor_id: str, actor_role: str
    ) -> CorrectiveAction:
        """Verify the effectiveness of a corrective action.

        Args:
            ca_id: UUID of the corrective action.
            notes: Verification notes.
            effective: Whether the action was effective.
            actor_id: ID of the user performing verification.
            actor_role: Role of the actor.

        Returns:
            The updated CorrectiveAction.

        Raises:
            ValueError: If corrective action not found.
        """
        result = await self.db.execute(select(CorrectiveAction).where(CorrectiveAction.id == ca_id))
        ca = result.scalar_one_or_none()
        if not ca:
            raise ValueError(f"Corrective action {ca_id} not found")

        ca.verification_notes = notes
        ca.effectiveness_verified = effective
        ca.completed_date = date.today()

        await self.audit.log_event(
            "corrective_action_verified", actor_id, actor_role,
            "nonconformance", str(ca.nonconformance_id), "verify",
            new_value=f"Effective: {effective}",
            reason=notes,
        )
        return ca

    async def close_nonconformance(
        self, nc_id: uuid.UUID, actor_id: str, actor_role: str
    ) -> Nonconformance:
        """Close a nonconformance after all actions are verified.

        Args:
            nc_id: UUID of the nonconformance.
            actor_id: ID of the user closing the NC.
            actor_role: Role of the actor.

        Returns:
            The closed Nonconformance.

        Raises:
            ValueError: If NC not found or has unverified actions.
        """
        result = await self.db.execute(select(Nonconformance).where(Nonconformance.id == nc_id))
        nc = result.scalar_one_or_none()
        if not nc:
            raise ValueError(f"Nonconformance {nc_id} not found")

        # Check all CAs are verified
        unverified = [ca for ca in nc.corrective_actions if not ca.effectiveness_verified]
        if unverified:
            raise ValueError(f"Cannot close: {len(unverified)} corrective action(s) not yet verified")

        nc.status = NonconformanceStatus.CLOSED
        nc.closed_date = datetime.now(timezone.utc)
        nc.closed_by_id = uuid.UUID(actor_id)

        await self.audit.log_event(
            "nonconformance_closed", actor_id, actor_role,
            "nonconformance", str(nc_id), "close",
        )
        return nc

    async def get_open_nonconformances(self) -> list[Nonconformance]:
        """Retrieve all open nonconformances.

        Returns:
            List of nonconformances not in CLOSED status.
        """
        result = await self.db.execute(
            select(Nonconformance).where(and_(
                Nonconformance.status != NonconformanceStatus.CLOSED,
                Nonconformance.is_deleted == False,
            )).order_by(Nonconformance.raised_date.desc())
        )
        return list(result.scalars().all())

    async def get_overdue_actions(self) -> list[CorrectiveAction]:
        """Find corrective actions past their due date.

        Returns:
            List of uncompleted corrective actions past due_date.
        """
        today = date.today()
        result = await self.db.execute(
            select(CorrectiveAction).where(and_(
                CorrectiveAction.due_date < today,
                CorrectiveAction.completed_date.is_(None),
            ))
        )
        return list(result.scalars().all())
