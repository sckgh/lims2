"""Equipment, calibration, checking, and maintenance models."""

import uuid
import enum
from datetime import datetime, date, timezone

from sqlalchemy import (
    String, Text, ForeignKey, Enum, DateTime, Date, Integer, Float, Boolean,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from lims.models.base import Base, TimestampMixin, SoftDeleteMixin


class EquipmentStatus(str, enum.Enum):
    """Operational status of a piece of equipment.

    Members cover the full lifecycle from ACTIVE through calibration and
    maintenance states to RETIRED.
    """

    ACTIVE = "active"
    CALIBRATION_DUE = "calibration_due"
    CALIBRATION_OVERDUE = "calibration_overdue"
    IN_CALIBRATION = "in_calibration"
    IN_MAINTENANCE = "in_maintenance"
    QUARANTINED = "quarantined"
    OUT_OF_SERVICE = "out_of_service"
    RETIRED = "retired"


class Equipment(Base, TimestampMixin, SoftDeleteMixin):
    """Laboratory equipment or reference standard.

    Attributes:
        equipment_id: Unique human-readable equipment identifier.
        name: Descriptive name of the equipment.
        manufacturer: Equipment manufacturer.
        model: Model designation.
        serial_number: Manufacturer serial number.
        equipment_type: Category (e.g. balance, spectrometer).
        status: Current operational status.
        calibration_interval_years: Required calibration frequency.
        next_calibration_due: Date the next calibration must occur by.
        is_reference_standard: Whether this item is a reference standard.
        calibrated_by: Calibrating body (NATA/MRA/NMI).
        custodian_id: User responsible for this equipment.
    """

    __tablename__ = "equipment"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    equipment_id: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    manufacturer: Mapped[str | None] = mapped_column(String(255), nullable=True)
    model: Mapped[str | None] = mapped_column(String(255), nullable=True)
    serial_number: Mapped[str | None] = mapped_column(String(255), nullable=True)
    equipment_type: Mapped[str] = mapped_column(
        String(100), nullable=False, index=True
    )

    status: Mapped[EquipmentStatus] = mapped_column(
        Enum(EquipmentStatus), default=EquipmentStatus.ACTIVE, nullable=False
    )
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Calibration schedule (from General Equipment Table)
    calibration_interval_years: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )
    checking_interval_months: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )
    last_calibration_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    next_calibration_due: Mapped[date | None] = mapped_column(Date, nullable=True)
    last_check_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    next_check_due: Mapped[date | None] = mapped_column(Date, nullable=True)

    # Reference standard fields
    is_reference_standard: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    calibrated_by: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )  # NATA/MRA/NMI

    custodian_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )

    calibrations: Mapped[list["Calibration"]] = relationship(
        back_populates="equipment",
        order_by="Calibration.calibration_date.desc()",
        lazy="selectin",
    )
    checks: Mapped[list["EquipmentCheck"]] = relationship(
        back_populates="equipment",
        order_by="EquipmentCheck.check_date.desc()",
        lazy="selectin",
    )
    maintenance_records: Mapped[list["MaintenanceRecord"]] = relationship(
        back_populates="equipment", lazy="selectin"
    )


class Calibration(Base, TimestampMixin):
    """Record of a single calibration event for a piece of equipment.

    Attributes:
        equipment_id: FK to the calibrated equipment.
        calibration_date: Date the calibration was performed.
        next_due_date: Date the next calibration is due.
        calibration_type: In-house or external calibration.
        performed_by: Person or organisation that performed the calibration.
        certificate_reference: External calibration certificate number.
        result: Outcome (pass, fail, limited).
        uncertainty: Measurement uncertainty of the calibration.
        reference_standards: JSON array of reference-standard IDs used.
    """

    __tablename__ = "calibrations"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    equipment_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("equipment.id"), nullable=False, index=True
    )
    calibration_date: Mapped[date] = mapped_column(Date, nullable=False)
    next_due_date: Mapped[date] = mapped_column(Date, nullable=False)

    calibration_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # in_house, external
    performed_by: Mapped[str] = mapped_column(String(255), nullable=False)
    certificate_reference: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    # Results
    result: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # pass, fail, limited
    uncertainty: Mapped[str | None] = mapped_column(String(100), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Reference standards used
    reference_standards: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )  # JSON array of standard IDs

    # Environmental conditions
    temperature: Mapped[str | None] = mapped_column(String(50), nullable=True)
    humidity: Mapped[str | None] = mapped_column(String(50), nullable=True)

    equipment: Mapped["Equipment"] = relationship(back_populates="calibrations")


class EquipmentCheck(Base, TimestampMixin):
    """Intermediate verification check between full calibrations.

    Attributes:
        equipment_id: FK to the checked equipment.
        check_date: Date the check was performed.
        check_type: Type of check (single_point, repeatability, functional).
        performed_by_id: User who performed the check.
        result: Outcome (pass, fail).
        measured_value: Observed measurement value.
        reference_value: Expected reference value.
        deviation: Difference between measured and reference values.
        repeatability_std_dev: Standard deviation for balance repeatability checks.
        minimum_mass: Minimum mass derived from balance checks (JTBD-03-05).
    """

    __tablename__ = "equipment_checks"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    equipment_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("equipment.id"), nullable=False, index=True
    )
    check_date: Mapped[date] = mapped_column(Date, nullable=False)
    check_type: Mapped[str] = mapped_column(
        String(100), nullable=False
    )  # single_point, repeatability, functional

    performed_by_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    result: Mapped[str] = mapped_column(String(50), nullable=False)  # pass, fail
    measured_value: Mapped[str | None] = mapped_column(String(100), nullable=True)
    reference_value: Mapped[str | None] = mapped_column(String(100), nullable=True)
    deviation: Mapped[str | None] = mapped_column(String(100), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Balance-specific (JTBD-03-05)
    repeatability_std_dev: Mapped[float | None] = mapped_column(Float, nullable=True)
    limit_of_performance: Mapped[float | None] = mapped_column(Float, nullable=True)
    minimum_mass: Mapped[float | None] = mapped_column(Float, nullable=True)

    equipment: Mapped["Equipment"] = relationship(back_populates="checks")


class MaintenanceRecord(Base, TimestampMixin):
    """Record of equipment maintenance activity.

    Attributes:
        equipment_id: FK to the maintained equipment.
        maintenance_date: Date maintenance was performed.
        maintenance_type: Category (preventive, corrective, repair).
        description: Details of the work performed.
        performed_by: Person or organisation that performed the maintenance.
        outcome: Result of the maintenance activity.
        requires_recalibration: Whether the equipment needs recalibration after this work.
    """

    __tablename__ = "maintenance_records"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    equipment_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("equipment.id"), nullable=False, index=True
    )
    maintenance_date: Mapped[date] = mapped_column(Date, nullable=False)
    maintenance_type: Mapped[str] = mapped_column(
        String(100), nullable=False
    )  # preventive, corrective, repair
    description: Mapped[str] = mapped_column(Text, nullable=False)
    performed_by: Mapped[str] = mapped_column(String(255), nullable=False)
    outcome: Mapped[str] = mapped_column(String(100), nullable=False)
    requires_recalibration: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    equipment: Mapped["Equipment"] = relationship(back_populates="maintenance_records")
