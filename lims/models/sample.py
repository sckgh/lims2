"""Sample registration, storage, and chain-of-custody tracking models."""

import uuid
import enum
from datetime import datetime, timezone

from sqlalchemy import String, Text, ForeignKey, Enum, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from lims.models.base import Base, TimestampMixin, SoftDeleteMixin


class SampleStatus(str, enum.Enum):
    """Lifecycle status of a sample.

    Members range from REGISTERED through testing stages to final
    disposition (DISPOSED, RETURNED) or hold (QUARANTINED).
    """

    REGISTERED = "registered"
    IN_STORAGE = "in_storage"
    IN_TESTING = "in_testing"
    TESTING_COMPLETE = "testing_complete"
    REPORTED = "reported"
    DISPOSED = "disposed"
    RETURNED = "returned"
    QUARANTINED = "quarantined"


class Sample(Base, TimestampMixin, SoftDeleteMixin):
    """Physical sample received for laboratory testing.

    Attributes:
        sample_id: Unique human-readable sample identifier.
        description: Free-text description of the sample.
        status: Current lifecycle status.
        customer_name: Name of the submitting customer.
        received_by: User who received the sample.
        received_at: Timestamp of sample receipt.
        condition_on_receipt: Condition notes recorded at intake.
        storage_location: Current storage location.
        is_forensic: Whether the sample is subject to forensic handling.
        case_number: Associated forensic case number, if applicable.
        chain_of_custody: Ordered chain-of-custody event history.
    """

    __tablename__ = "samples"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    sample_id: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, index=True
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[SampleStatus] = mapped_column(
        Enum(SampleStatus), default=SampleStatus.REGISTERED, nullable=False
    )

    # Customer info
    customer_name: Mapped[str] = mapped_column(String(255), nullable=False)
    customer_reference: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Receipt info
    received_by: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    condition_on_receipt: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Storage
    storage_location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    storage_conditions: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Forensic fields
    is_forensic: Mapped[bool] = mapped_column(default=False, nullable=False)
    case_number: Mapped[str | None] = mapped_column(
        String(100), nullable=True, index=True
    )
    seal_status: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Disposal
    disposal_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    disposal_method: Mapped[str | None] = mapped_column(String(255), nullable=True)
    disposal_approved_by: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )

    # Relationships
    chain_of_custody: Mapped[list["ChainOfCustodyEvent"]] = relationship(
        back_populates="sample",
        order_by="ChainOfCustodyEvent.event_time",
        lazy="selectin",
    )


class ChainOfCustodyEvent(Base):
    """Immutable chain-of-custody record per JTBD-08-02. Never updated or deleted.

    Attributes:
        sample_id: FK to the sample this event belongs to.
        event_time: Timestamp when the custody event occurred.
        from_person_id: User transferring custody (None on initial receipt).
        to_person_id: User receiving custody.
        action: Event type (received, transferred, stored, retrieved, sealed,
            unsealed, disposed).
        location: Physical location associated with the event.
        seal_status: Seal condition at time of event.
    """

    __tablename__ = "chain_of_custody_events"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    sample_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("samples.id"), nullable=False, index=True
    )
    event_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    from_person_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    to_person_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )

    action: Mapped[str] = mapped_column(
        String(100), nullable=False
    )  # received, transferred, stored, retrieved, sealed, unsealed, disposed
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    seal_status: Mapped[str | None] = mapped_column(String(100), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    sample: Mapped["Sample"] = relationship(back_populates="chain_of_custody")
