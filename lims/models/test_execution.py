"""Test request execution, results recording, and method reference models."""

import uuid
import enum
from datetime import datetime, timezone

from sqlalchemy import String, Text, ForeignKey, Enum, DateTime, Float, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from lims.models.base import Base, TimestampMixin, SoftDeleteMixin


class TestRequestStatus(str, enum.Enum):
    """Workflow status of a test request.

    Members: PENDING, IN_PROGRESS, COMPLETED, CANCELLED, ON_HOLD.
    """

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    ON_HOLD = "on_hold"


class TestRequest(Base, TimestampMixin, SoftDeleteMixin):
    """Request to perform a specific test method on a sample.

    Attributes:
        request_id: Unique human-readable request identifier.
        sample_id: FK to the sample under test.
        method_id: FK to the test method to be applied.
        status: Current workflow status.
        priority: Urgency level (e.g. normal, urgent).
        assigned_to_id: User assigned to execute the test.
        environmental_conditions: JSON snapshot of lab conditions during testing.
        method_deviations: Free-text description of any deviations from the method.
        results: Test results produced by this request.
    """

    __tablename__ = "test_requests"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    request_id: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, index=True
    )
    sample_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("samples.id"), nullable=False, index=True
    )
    method_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("method_references.id"), nullable=False
    )

    status: Mapped[TestRequestStatus] = mapped_column(
        Enum(TestRequestStatus), default=TestRequestStatus.PENDING, nullable=False
    )
    priority: Mapped[str] = mapped_column(String(50), default="normal", nullable=False)

    assigned_to_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Environmental conditions during test
    environmental_conditions: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # Method deviations
    method_deviations: Mapped[str | None] = mapped_column(Text, nullable=True)

    results: Mapped[list["TestResult"]] = relationship(
        back_populates="test_request", lazy="selectin"
    )
    method: Mapped["MethodReference"] = relationship(lazy="selectin")


class TestResult(Base, TimestampMixin):
    """Individual test result — original values preserved per JTBD-09-02.

    Attributes:
        test_request_id: FK to the parent test request.
        parameter: Name of the measured parameter.
        value: Recorded measurement value.
        unit: Unit of measurement.
        uncertainty: Measurement uncertainty expression.
        specification: Applicable specification limit.
        pass_fail: Conformity outcome against the specification.
        recorded_by_id: User who recorded the result (JTBD-09-01).
        reviewed_by_id: User who reviewed the result.
        is_rejected: Whether this result has been rejected (JTBD-09-06).
        equipment_ids: JSON list of equipment IDs used for this measurement.
        is_accredited: Whether the result falls under accredited scope.
    """

    __tablename__ = "test_results"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    test_request_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("test_requests.id"),
        nullable=False,
        index=True,
    )

    parameter: Mapped[str] = mapped_column(String(255), nullable=False)
    value: Mapped[str] = mapped_column(String(255), nullable=False)
    unit: Mapped[str] = mapped_column(String(50), nullable=False)
    uncertainty: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Specification comparison
    specification: Mapped[str | None] = mapped_column(String(255), nullable=True)
    pass_fail: Mapped[str | None] = mapped_column(String(20), nullable=True)

    # Personnel at critical step (JTBD-09-01)
    recorded_by_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    reviewed_by_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )

    # Rejection tracking (JTBD-09-06)
    is_rejected: Mapped[bool] = mapped_column(default=False, nullable=False)
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Equipment used
    equipment_ids: Mapped[list | None] = mapped_column(JSON, nullable=True)

    is_accredited: Mapped[bool] = mapped_column(default=True, nullable=False)

    test_request: Mapped["TestRequest"] = relationship(back_populates="results")


class MethodReference(Base, TimestampMixin, SoftDeleteMixin):
    """Reference to a test or calibration method.

    Attributes:
        method_id: Unique human-readable method identifier.
        title: Full title of the method.
        version: Current version string.
        standard_reference: External standard reference (e.g. AS/NZS number).
        method_type: Standard or in-house method.
        is_accredited: Whether the method is within accredited scope.
        validation_status: Current validation state.
        interpretive_decisions: Documented interpretive decisions (JTBD-06-02).
    """

    __tablename__ = "method_references"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    method_id: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    standard_reference: Mapped[str | None] = mapped_column(String(255), nullable=True)

    method_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # standard, in_house
    is_accredited: Mapped[bool] = mapped_column(default=True, nullable=False)

    # Validation status
    validation_status: Mapped[str] = mapped_column(
        String(50), default="validated", nullable=False
    )
    validation_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Interpretive decisions (JTBD-06-02)
    interpretive_decisions: Mapped[str | None] = mapped_column(Text, nullable=True)
