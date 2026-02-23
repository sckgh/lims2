import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Text, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from lims.models.base import Base


class AuditEvent(Base):
    """
    Immutable audit trail event. Per ISO 17025 §7.5.1 and ALCOA+ principles.

    This table is INSERT-only. No UPDATE or DELETE operations are permitted.
    The database user should have only INSERT and SELECT grants on this table.
    """

    __tablename__ = "audit_events"
    __table_args__ = (
        Index("ix_audit_resource", "resource_type", "resource_id"),
        Index("ix_audit_actor", "actor_id", "timestamp"),
        Index("ix_audit_event_type", "event_type", "timestamp"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    actor_id: Mapped[str] = mapped_column(String(255), nullable=False)
    actor_role: Mapped[str] = mapped_column(String(100), nullable=False)

    resource_type: Mapped[str] = mapped_column(String(100), nullable=False)
    resource_id: Mapped[str] = mapped_column(String(255), nullable=False)
    action: Mapped[str] = mapped_column(String(50), nullable=False)

    previous_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    new_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    correlation_id: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )
    digital_signature: Mapped[str] = mapped_column(String(128), nullable=False)
    chain_hash: Mapped[str] = mapped_column(String(128), nullable=False)
