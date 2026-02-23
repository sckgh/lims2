"""Personnel management, qualifications, training, and competence models."""

import uuid
from datetime import datetime, date, timezone

from sqlalchemy import String, Text, ForeignKey, DateTime, Date, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from lims.models.base import Base, TimestampMixin, SoftDeleteMixin


class Personnel(Base, TimestampMixin, SoftDeleteMixin):
    """Laboratory staff member linked to a user account.

    Attributes:
        user_id: FK to the associated User (one-to-one).
        employee_id: Unique human-readable employee identifier.
        position: Job title or role description.
        department: Organisational department.
        start_date: Date the person joined the laboratory.
        qualifications: Formal qualifications held.
        training_records: Completed training activities.
        competence_assessments: Competence evaluation records.
    """

    __tablename__ = "personnel"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), unique=True, nullable=False
    )
    employee_id: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, index=True
    )

    position: Mapped[str] = mapped_column(String(255), nullable=False)
    department: Mapped[str | None] = mapped_column(String(255), nullable=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)

    qualifications: Mapped[list["Qualification"]] = relationship(
        back_populates="personnel", lazy="selectin"
    )
    training_records: Mapped[list["TrainingRecord"]] = relationship(
        back_populates="personnel", lazy="selectin"
    )
    competence_assessments: Mapped[list["CompetenceAssessment"]] = relationship(
        back_populates="personnel", lazy="selectin"
    )


class Qualification(Base, TimestampMixin):
    """Formal qualification held by a member of personnel.

    Attributes:
        personnel_id: FK to the owning personnel record.
        qualification_type: Category (degree, certification, licence, registration).
        title: Name of the qualification.
        issuing_body: Organisation that issued the qualification.
        date_obtained: Date the qualification was awarded.
        expiry_date: Expiry date, if applicable.
        reference_number: Certificate or registration number.
    """

    __tablename__ = "qualifications"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    personnel_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("personnel.id"), nullable=False, index=True
    )

    qualification_type: Mapped[str] = mapped_column(
        String(100), nullable=False
    )  # degree, certification, licence, registration
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    issuing_body: Mapped[str] = mapped_column(String(255), nullable=False)
    date_obtained: Mapped[date] = mapped_column(Date, nullable=False)
    expiry_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    reference_number: Mapped[str | None] = mapped_column(String(255), nullable=True)

    personnel: Mapped["Personnel"] = relationship(back_populates="qualifications")


class TrainingRecord(Base, TimestampMixin):
    """Record of a training activity completed by personnel.

    Attributes:
        personnel_id: FK to the owning personnel record.
        training_title: Title of the training course or activity.
        training_type: Delivery mode (internal, external, on_the_job).
        provider: Organisation or person that delivered the training.
        date_completed: Date the training was completed.
        assessment_result: Outcome of any assessment (pass, fail, n/a).
    """

    __tablename__ = "training_records"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    personnel_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("personnel.id"), nullable=False, index=True
    )

    training_title: Mapped[str] = mapped_column(String(500), nullable=False)
    training_type: Mapped[str] = mapped_column(
        String(100), nullable=False
    )  # internal, external, on_the_job
    provider: Mapped[str | None] = mapped_column(String(255), nullable=True)
    date_completed: Mapped[date] = mapped_column(Date, nullable=False)
    assessment_result: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )  # pass, fail, n/a
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    personnel: Mapped["Personnel"] = relationship(back_populates="training_records")


class CompetenceAssessment(Base, TimestampMixin):
    """Competence evaluation of personnel for a specific activity.

    Attributes:
        personnel_id: FK to the assessed personnel record.
        activity: Description of the activity being assessed.
        method_reference: Associated test method, if applicable.
        assessed_date: Date the assessment was conducted.
        assessed_by_id: User who performed the assessment.
        result: Outcome (competent, not_yet_competent, requires_supervision).
        next_assessment_due: Scheduled date for the next reassessment.
    """

    __tablename__ = "competence_assessments"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    personnel_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("personnel.id"), nullable=False, index=True
    )

    activity: Mapped[str] = mapped_column(String(500), nullable=False)
    method_reference: Mapped[str | None] = mapped_column(String(255), nullable=True)
    assessed_date: Mapped[date] = mapped_column(Date, nullable=False)
    assessed_by_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )

    result: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # competent, not_yet_competent, requires_supervision
    next_assessment_due: Mapped[date | None] = mapped_column(Date, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    personnel: Mapped["Personnel"] = relationship(
        back_populates="competence_assessments"
    )
