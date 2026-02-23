"""Equipment calibration scheduling and assurance service.

Manages calibration due-date tracking, overdue equipment detection,
balance user-check calculations, and equipment status per JTBD-03
and the General Equipment Table.
"""

import uuid
from datetime import date, timedelta

from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from lims.logging_config import get_logger
from lims.models.equipment import Equipment, EquipmentStatus, Calibration, EquipmentCheck
from lims.services.audit_service import AuditService

logger = get_logger(__name__)


class EquipmentService:
    """Manages equipment lifecycle, calibration scheduling, and checks.

    Attributes:
        db: Async database session.
        audit: Audit trail service.
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.audit = AuditService(db)

    async def get_overdue_calibrations(self) -> list[Equipment]:
        """Find all equipment with overdue calibrations.

        Returns:
            List of equipment past their next_calibration_due date.
        """
        today = date.today()
        result = await self.db.execute(
            select(Equipment).where(and_(
                Equipment.next_calibration_due < today,
                Equipment.is_deleted == False,
                Equipment.status != EquipmentStatus.RETIRED,
            ))
        )
        return list(result.scalars().all())

    async def get_upcoming_calibrations(self, days: int = 30) -> list[Equipment]:
        """Find equipment with calibrations due within a given window.

        Args:
            days: Number of days to look ahead.

        Returns:
            List of equipment due for calibration within the window.
        """
        today = date.today()
        cutoff = today + timedelta(days=days)
        result = await self.db.execute(
            select(Equipment).where(and_(
                Equipment.next_calibration_due >= today,
                Equipment.next_calibration_due <= cutoff,
                Equipment.is_deleted == False,
                Equipment.status != EquipmentStatus.RETIRED,
            )).order_by(Equipment.next_calibration_due.asc())
        )
        return list(result.scalars().all())

    async def update_calibration_status(self, actor_id: str, actor_role: str) -> int:
        """Scan all equipment and update status based on calibration dates.

        Transitions equipment to CALIBRATION_DUE (within 30 days) or
        CALIBRATION_OVERDUE (past due) and logs audit events for each change.

        Args:
            actor_id: ID of the user/system triggering the scan.
            actor_role: Role of the actor.

        Returns:
            Number of equipment records whose status was changed.
        """
        today = date.today()
        cutoff = today + timedelta(days=30)
        changed = 0

        result = await self.db.execute(
            select(Equipment).where(and_(
                Equipment.is_deleted == False,
                Equipment.status.in_([EquipmentStatus.ACTIVE, EquipmentStatus.CALIBRATION_DUE]),
                Equipment.next_calibration_due.isnot(None),
            ))
        )
        equipment_list = result.scalars().all()

        for eq in equipment_list:
            new_status = None
            if eq.next_calibration_due < today and eq.status != EquipmentStatus.CALIBRATION_OVERDUE:
                new_status = EquipmentStatus.CALIBRATION_OVERDUE
            elif today <= eq.next_calibration_due <= cutoff and eq.status == EquipmentStatus.ACTIVE:
                new_status = EquipmentStatus.CALIBRATION_DUE

            if new_status:
                old = eq.status.value
                eq.status = new_status
                changed += 1
                await self.audit.log_event(
                    "equipment_status_changed", actor_id, actor_role,
                    "equipment", str(eq.id), "update",
                    previous_value=old, new_value=new_status.value,
                    reason="Automated calibration status scan",
                )
                logger.info("equipment_status_updated", equipment_id=eq.equipment_id, from_status=old, to_status=new_status.value)

        return changed

    async def quarantine_equipment(
        self, equipment_id: uuid.UUID, reason: str, actor_id: str, actor_role: str
    ) -> Equipment:
        """Quarantine equipment and log the action.

        Args:
            equipment_id: UUID of the equipment.
            reason: Reason for quarantine.
            actor_id: ID of the user performing quarantine.
            actor_role: Role of the actor.

        Returns:
            The quarantined Equipment record.

        Raises:
            ValueError: If equipment not found.
        """
        result = await self.db.execute(select(Equipment).where(Equipment.id == equipment_id))
        eq = result.scalar_one_or_none()
        if not eq:
            raise ValueError(f"Equipment {equipment_id} not found")

        old = eq.status.value
        eq.status = EquipmentStatus.QUARANTINED

        await self.audit.log_event(
            "equipment_quarantined", actor_id, actor_role,
            "equipment", str(equipment_id), "quarantine",
            previous_value=old, new_value="quarantined", reason=reason,
        )
        return eq

    @staticmethod
    def calculate_balance_minimum_mass(
        repeatability_std_dev: float, required_uncertainty_pct: float = 1.0
    ) -> float:
        """Calculate minimum mass for a balance per JTBD-03-05.

        Uses the formula: minimum_mass = (2 * repeatability_std_dev) / (required_uncertainty_pct / 100)

        Args:
            repeatability_std_dev: Standard deviation from repeatability test (mg).
            required_uncertainty_pct: Required relative uncertainty as percentage. Defaults to 1.0%.

        Returns:
            Minimum mass in the same unit as repeatability_std_dev.
        """
        if required_uncertainty_pct <= 0:
            raise ValueError("Required uncertainty must be positive")
        return (2 * repeatability_std_dev) / (required_uncertainty_pct / 100)
