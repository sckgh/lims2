"""Proficiency testing participation and result tracking models.

Implements JTBD-11-03 through 11-07 and ISO 17025 §7.7.2, plus
NATA requirement for PT participation at least every 2 years per
major scope area.
"""

import uuid
import enum
from datetime import date, datetime, timezone

from sqlalchemy import String, Text, ForeignKey, Enum, DateTime, Date, Float, Boolean, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from lims.models.base import Base, TimestampMixin, SoftDeleteMixin


class PTStatus(str, enum.Enum):
    """Status of a proficiency testing round.

    Members: REGISTERED, SAMPLE_RECEIVED, IN_PROGRESS, RESULTS_SUBMITTED,
    REPORT_RECEIVED, CLOSED.
    """

    REGISTERED = "registered"
    SAMPLE_RECEIVED = "sample_received"
    IN_PROGRESS = "in_progress"
    RESULTS_SUBMITTED = "results_submitted"
    REPORT_RECEIVED = "report_received"
    CLOSED = "closed"


class PTOutcome(str, enum.Enum):
    """Outcome classification for PT results.

    Members: SATISFACTORY, QUESTIONABLE, UNSATISFACTORY.
    """

    SATISFACTORY = "satisfactory"
    QUESTIONABLE = "questionable"
    UNSATISFACTORY = "unsatisfactory"


class ProficiencyTestRound(Base, TimestampMixin, SoftDeleteMixin):
    """A proficiency testing round/program participation.

    Attributes:
        round_id: Human-readable round identifier.
        provider: PT provider name.
        program_name: Name of the PT program.
        scope_area: Laboratory scope area covered.
        status: Current status.
        registration_date: Date of registration.
        due_date: Results submission deadline.
        results: Individual PT results for this round.
    """

    __tablename__ = "proficiency_test_rounds"

    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    round_id: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    provider: Mapped[str] = mapped_column(String(255), nullable=False)
    program_name: Mapped[str] = mapped_column(String(255), nullable=False)
    scope_area: Mapped[str] = mapped_column(String(255), nullable=False, index=True)

    status: Mapped[PTStatus] = mapped_column(
        Enum(PTStatus), default=PTStatus.REGISTERED, nullable=False
    )

    registration_date: Mapped[date] = mapped_column(Date, nullable=False)
    sample_received_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    results_submitted_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    report_received_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    coordinator_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )

    results: Mapped[list["ProficiencyTestResult"]] = relationship(
        back_populates="round", lazy="selectin"
    )


class ProficiencyTestResult(Base, TimestampMixin):
    """Individual result within a PT round.

    Attributes:
        round_id: FK to the parent PT round.
        parameter: Name of the tested parameter.
        lab_value: Laboratory's reported value.
        assigned_value: Assigned (reference) value from PT provider.
        z_score: Calculated z-score.
        outcome: Performance classification.
        method_id: FK to the method used.
        analyst_id: FK to the analyst who performed the test.
    """

    __tablename__ = "proficiency_test_results"

    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    round_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("proficiency_test_rounds.id"), nullable=False, index=True
    )

    parameter: Mapped[str] = mapped_column(String(255), nullable=False)
    lab_value: Mapped[str] = mapped_column(String(100), nullable=False)
    lab_uncertainty: Mapped[str | None] = mapped_column(String(100), nullable=True)
    assigned_value: Mapped[str | None] = mapped_column(String(100), nullable=True)
    z_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    en_number: Mapped[float | None] = mapped_column(Float, nullable=True)

    outcome: Mapped[PTOutcome | None] = mapped_column(Enum(PTOutcome), nullable=True)

    method_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("method_references.id"), nullable=True
    )
    analyst_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )

    corrective_action_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    nonconformance_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("nonconformances.id"), nullable=True
    )

    round: Mapped["ProficiencyTestRound"] = relationship(back_populates="results")
