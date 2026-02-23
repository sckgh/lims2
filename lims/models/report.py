"""Report generation, versioning, and conformity-statement models."""

import uuid
import enum
from datetime import datetime, timezone

from sqlalchemy import (
    String, Text, ForeignKey, Enum, DateTime, Boolean, Integer, JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from lims.models.base import Base, TimestampMixin, SoftDeleteMixin


class ReportStatus(str, enum.Enum):
    """Publication lifecycle status of a report.

    Members: DRAFT, PRELIMINARY, FINAL, AMENDED, SUPERSEDED.
    """

    DRAFT = "draft"
    PRELIMINARY = "preliminary"
    FINAL = "final"
    AMENDED = "amended"
    SUPERSEDED = "superseded"


class ReportType(str, enum.Enum):
    """Category of report.

    Members: TEST, CALIBRATION, SAMPLING, SOFTWARE_TEST, FORENSIC.
    """

    TEST = "test"
    CALIBRATION = "calibration"
    SAMPLING = "sampling"
    SOFTWARE_TEST = "software_test"
    FORENSIC = "forensic"


class Report(Base, TimestampMixin, SoftDeleteMixin):
    """Laboratory test or calibration report.

    Attributes:
        report_number: Unique human-readable report number.
        report_type: Category of report.
        status: Publication lifecycle status.
        title: Report title.
        sample_id: FK to the associated sample.
        test_request_id: FK to the associated test request.
        is_nata_endorsed: Whether the report carries NATA endorsement.
        contains_non_accredited: Whether the report includes non-accredited results.
        prepared_by_id: User who prepared the report.
        approved_by_id: Authorised signatory who approved the report.
        versions: Immutable version-history snapshots.
        conformity_statements: Conformity statements included in this report.
    """

    __tablename__ = "reports"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    report_number: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, index=True
    )
    report_type: Mapped[ReportType] = mapped_column(Enum(ReportType), nullable=False)
    status: Mapped[ReportStatus] = mapped_column(
        Enum(ReportStatus), default=ReportStatus.DRAFT, nullable=False
    )

    title: Mapped[str] = mapped_column(String(500), nullable=False)

    # References
    sample_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("samples.id"), nullable=True
    )
    test_request_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("test_requests.id"), nullable=True
    )
    preliminary_report_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id"), nullable=True
    )

    # Content
    content_markdown: Mapped[str | None] = mapped_column(Text, nullable=True)

    # NATA endorsement
    is_nata_endorsed: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    contains_non_accredited: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    # Authorisation
    prepared_by_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    approved_by_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    approved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    released_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Pagination
    total_pages: Mapped[int | None] = mapped_column(Integer, nullable=True)

    versions: Mapped[list["ReportVersion"]] = relationship(
        back_populates="report",
        order_by="ReportVersion.version_number",
        lazy="selectin",
    )
    conformity_statements: Mapped[list["ConformityStatement"]] = relationship(
        back_populates="report", lazy="selectin"
    )


class ReportVersion(Base, TimestampMixin):
    """Immutable version-history snapshot for a report.

    Attributes:
        report_id: FK to the parent report.
        version_number: Sequential version number.
        content_snapshot: Full content at time of version creation.
        change_reason: Explanation for the amendment.
        created_by_id: User who created this version.
    """

    __tablename__ = "report_versions"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    report_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id"), nullable=False, index=True
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    content_snapshot: Mapped[str] = mapped_column(Text, nullable=False)
    change_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )

    report: Mapped["Report"] = relationship(back_populates="versions")


class ConformityStatement(Base, TimestampMixin):
    """Statement of conformity per JTBD-12-06 / §7.8.6.

    Attributes:
        report_id: FK to the parent report.
        specification_id: Identifier of the specification being assessed.
        specification_limits: Acceptable limits for the specification.
        measured_value: Value observed during testing.
        uncertainty: Measurement uncertainty for the result.
        decision_rule: Decision rule applied (1–4 per §7.8.6.1).
        conformity_result: Outcome (conforms, does_not_conform, unable_to_determine).
        is_regulatory: Whether this statement relates to a regulatory requirement.
    """

    __tablename__ = "conformity_statements"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    report_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id"), nullable=False, index=True
    )

    specification_id: Mapped[str] = mapped_column(String(255), nullable=False)
    specification_limits: Mapped[str] = mapped_column(String(255), nullable=False)
    measured_value: Mapped[str] = mapped_column(String(100), nullable=False)
    uncertainty: Mapped[str] = mapped_column(String(100), nullable=False)

    # Decision rule (1-4 per §7.8.6.1)
    decision_rule: Mapped[str] = mapped_column(String(100), nullable=False)
    decision_rule_description: Mapped[str] = mapped_column(Text, nullable=False)

    # Outcome
    conformity_result: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # conforms, does_not_conform, unable_to_determine
    is_regulatory: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    report: Mapped["Report"] = relationship(back_populates="conformity_statements")
