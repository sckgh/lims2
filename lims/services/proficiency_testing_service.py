"""Proficiency testing management service.

Tracks PT program participation, result recording, and compliance
with NATA's requirement for PT at least every 2 years per scope area
(JTBD-11-03 through 11-07).
"""

import uuid
from datetime import date, timedelta

from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from lims.logging_config import get_logger
from lims.models.proficiency_testing import (
    ProficiencyTestRound, PTStatus, ProficiencyTestResult, PTOutcome,
)
from lims.services.audit_service import AuditService

logger = get_logger(__name__)


class ProficiencyTestingService:
    """Manages proficiency testing participation and compliance.

    Attributes:
        db: Async database session.
        audit: Audit trail service.
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.audit = AuditService(db)

    async def register_round(
        self, round_id: str, provider: str, program_name: str,
        scope_area: str, registration_date: date,
        coordinator_id: uuid.UUID | None = None,
        due_date: date | None = None,
        actor_id: str = "system", actor_role: str = "system",
    ) -> ProficiencyTestRound:
        """Register participation in a new PT round.

        Args:
            round_id: Human-readable round identifier.
            provider: PT provider name.
            program_name: Program name.
            scope_area: Laboratory scope area.
            registration_date: Date of registration.
            coordinator_id: Optional coordinator user ID.
            due_date: Results submission deadline.
            actor_id: ID of the user registering.
            actor_role: Role of the actor.

        Returns:
            The created ProficiencyTestRound.
        """
        pt_round = ProficiencyTestRound(
            round_id=round_id, provider=provider, program_name=program_name,
            scope_area=scope_area, registration_date=registration_date,
            coordinator_id=coordinator_id, due_date=due_date,
        )
        self.db.add(pt_round)
        await self.db.flush()

        await self.audit.log_event(
            "pt_round_registered", actor_id, actor_role,
            "pt_round", str(pt_round.id), "create",
            new_value=f"{provider} - {program_name} ({scope_area})",
        )
        return pt_round

    async def record_result(
        self, round_uuid: uuid.UUID, parameter: str, lab_value: str,
        lab_uncertainty: str | None = None,
        assigned_value: str | None = None,
        z_score: float | None = None,
        outcome: PTOutcome | None = None,
        method_id: uuid.UUID | None = None,
        analyst_id: uuid.UUID | None = None,
        actor_id: str = "system", actor_role: str = "system",
    ) -> ProficiencyTestResult:
        """Record a result for a PT round.

        Args:
            round_uuid: UUID of the PT round.
            parameter: Tested parameter name.
            lab_value: Laboratory's reported value.
            lab_uncertainty: Reported measurement uncertainty.
            assigned_value: Reference value from PT provider.
            z_score: Calculated z-score.
            outcome: Performance classification.
            method_id: FK to method used.
            analyst_id: FK to analyst.
            actor_id: ID of the user recording.
            actor_role: Role of the actor.

        Returns:
            The created ProficiencyTestResult.
        """
        pt_result = ProficiencyTestResult(
            round_id=round_uuid, parameter=parameter, lab_value=lab_value,
            lab_uncertainty=lab_uncertainty, assigned_value=assigned_value,
            z_score=z_score, outcome=outcome,
            method_id=method_id, analyst_id=analyst_id,
        )
        self.db.add(pt_result)
        await self.db.flush()

        event_type = "pt_result_unsatisfactory" if outcome == PTOutcome.UNSATISFACTORY else "pt_result_recorded"
        await self.audit.log_event(
            event_type, actor_id, actor_role,
            "pt_round", str(round_uuid), "record_result",
            new_value=f"{parameter}: {lab_value} (z={z_score})",
        )

        if outcome == PTOutcome.UNSATISFACTORY:
            logger.warning("pt_unsatisfactory_result", round_id=str(round_uuid), parameter=parameter, z_score=z_score)

        return pt_result

    async def check_scope_compliance(self) -> list[dict]:
        """Check all scope areas for NATA PT compliance (every 2 years).

        Returns:
            List of dicts with scope_area, last_participation_date,
            is_compliant, and days_since_last fields.
        """
        two_years_ago = date.today() - timedelta(days=730)

        # Get distinct scope areas and their latest participation
        result = await self.db.execute(
            select(
                ProficiencyTestRound.scope_area,
                func.max(ProficiencyTestRound.registration_date).label("last_date"),
            )
            .where(ProficiencyTestRound.is_deleted == False)
            .group_by(ProficiencyTestRound.scope_area)
        )

        compliance = []
        for row in result.all():
            scope_area = row[0]
            last_date = row[1]
            is_compliant = last_date >= two_years_ago if last_date else False
            days_since = (date.today() - last_date).days if last_date else None

            compliance.append({
                "scope_area": scope_area,
                "last_participation_date": last_date.isoformat() if last_date else None,
                "is_compliant": is_compliant,
                "days_since_last": days_since,
            })

        return compliance

    async def get_unsatisfactory_results(self) -> list[ProficiencyTestResult]:
        """Retrieve all unsatisfactory PT results requiring follow-up.

        Returns:
            List of PT results with UNSATISFACTORY outcome.
        """
        result = await self.db.execute(
            select(ProficiencyTestResult).where(
                ProficiencyTestResult.outcome == PTOutcome.UNSATISFACTORY
            ).order_by(ProficiencyTestResult.created_at.desc())
        )
        return list(result.scalars().all())
