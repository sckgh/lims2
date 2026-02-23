"""Nonconformance and corrective/preventive action (CAPA) models.

Implements JTBD-14-04 (nonconformance management) and supports the
nonconformance-CAPA workflow defined in docs/workflows/nonconformance-capa.md.
"""

import uuid
import enum
from datetime import datetime, date, timezone

from sqlalchemy import String, Text, ForeignKey, Enum, DateTime, Date, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from lims.models.base import Base, TimestampMixin, SoftDeleteMixin


class NonconformanceStatus(str, enum.Enum):
    """Lifecycle status of a nonconformance record.

    Members: OPEN, INVESTIGATING, CORRECTIVE_ACTION, VERIFICATION, CLOSED.
    """

    OPEN = "open"
    INVESTIGATING = "investigating"
    CORRECTIVE_ACTION = "corrective_action"
    VERIFICATION = "verification"
    CLOSED = "closed"


class NonconformanceSeverity(str, enum.Enum):
    """Severity classification.

    Members: MINOR, MAJOR, CRITICAL.
    """

    MINOR = "minor"
    MAJOR = "major"
    CRITICAL = "critical"


class Nonconformance(Base, TimestampMixin, SoftDeleteMixin):
    """A nonconformance record per ISO 17025 §7.10.

    Attributes:
        nc_number: Human-readable nonconformance identifier.
        title: Brief description of the nonconformance.
        description: Detailed description.
        severity: Severity classification.
        status: Current lifecycle status.
        source: Origin (audit, customer_complaint, internal, proficiency_testing).
        raised_by_id: User who raised the nonconformance.
        assigned_to_id: User responsible for investigation/resolution.
        related_sample_id: Optional FK to the related sample.
        related_equipment_id: Optional FK to the related equipment.
        root_cause: Root cause analysis.
        corrective_actions: List of associated corrective actions.
    """

    __tablename__ = "nonconformances"

    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nc_number: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    severity: Mapped[NonconformanceSeverity] = mapped_column(
        Enum(NonconformanceSeverity), nullable=False
    )
    status: Mapped[NonconformanceStatus] = mapped_column(
        Enum(NonconformanceStatus), default=NonconformanceStatus.OPEN, nullable=False
    )
    source: Mapped[str] = mapped_column(String(100), nullable=False)

    raised_by_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    raised_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    assigned_to_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )

    # Related entities
    related_sample_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("samples.id"), nullable=True
    )
    related_equipment_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("equipment.id"), nullable=True
    )

    # Investigation
    root_cause: Mapped[str | None] = mapped_column(Text, nullable=True)
    impact_assessment: Mapped[str | None] = mapped_column(Text, nullable=True)
    immediate_action: Mapped[str | None] = mapped_column(Text, nullable=True)

    closed_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    closed_by_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )

    corrective_actions: Mapped[list["CorrectiveAction"]] = relationship(
        back_populates="nonconformance", lazy="selectin"
    )


class CorrectiveAction(Base, TimestampMixin):
    """Corrective or preventive action linked to a nonconformance.

    Attributes:
        nonconformance_id: FK to the parent nonconformance.
        action_type: Type (corrective, preventive).
        description: Details of the action.
        assigned_to_id: User responsible.
        due_date: Target completion date.
        completed_date: Actual completion date.
        effectiveness_verified: Whether the action's effectiveness has been confirmed.
    """

    __tablename__ = "corrective_actions"

    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nonconformance_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("nonconformances.id"), nullable=False, index=True
    )
    action_type: Mapped[str] = mapped_column(String(50), nullable=False)  # corrective, preventive
    description: Mapped[str] = mapped_column(Text, nullable=False)

    assigned_to_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    completed_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    verification_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    effectiveness_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    nonconformance: Mapped["Nonconformance"] = relationship(back_populates="corrective_actions")
