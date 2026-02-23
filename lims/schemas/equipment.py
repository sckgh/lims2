"""Pydantic schemas for equipment, calibration, and equipment checks."""

import uuid
from datetime import date, datetime
from pydantic import BaseModel, Field

class EquipmentCreate(BaseModel):
    """Schema for registering a new piece of equipment.

    Attributes:
        equipment_id: Lab-assigned equipment identifier.
        name: Equipment name.
        manufacturer: Manufacturer name.
        model: Model designation.
        serial_number: Serial number.
        equipment_type: Category/type of equipment.
        location: Current location.
        calibration_interval_years: Calibration interval in years.
        checking_interval_months: Intermediate check interval in months.
        is_reference_standard: Whether this is a reference standard.
        custodian_id: UUID of the responsible custodian.
    """

    equipment_id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    manufacturer: str | None = None
    model: str | None = None
    serial_number: str | None = None
    equipment_type: str = Field(..., max_length=100)
    location: str | None = None
    calibration_interval_years: int | None = None
    checking_interval_months: int | None = None
    is_reference_standard: bool = False
    custodian_id: uuid.UUID | None = None

class EquipmentResponse(BaseModel):
    """Schema for equipment data returned in API responses.

    Attributes:
        id: Internal UUID.
        equipment_id: Lab-assigned equipment identifier.
        name: Equipment name.
        status: Current equipment status.
        last_calibration_date: Date of most recent calibration.
        next_calibration_due: Date the next calibration is due.
        is_reference_standard: Whether this is a reference standard.
        created_at: Record creation timestamp.
    """

    id: uuid.UUID
    equipment_id: str
    name: str
    manufacturer: str | None
    model: str | None
    serial_number: str | None
    equipment_type: str
    status: str
    location: str | None
    calibration_interval_years: int | None
    checking_interval_months: int | None
    last_calibration_date: date | None
    next_calibration_due: date | None
    is_reference_standard: bool
    created_at: datetime
    model_config = {"from_attributes": True}

class EquipmentUpdate(BaseModel):
    """Schema for partially updating equipment.

    Attributes:
        name: Updated name.
        status: Updated status.
        location: Updated location.
        calibration_interval_years: Updated calibration interval.
        checking_interval_months: Updated check interval.
    """

    name: str | None = None
    status: str | None = None
    location: str | None = None
    calibration_interval_years: int | None = None
    checking_interval_months: int | None = None

class CalibrationCreate(BaseModel):
    """Schema for recording a calibration event.

    Attributes:
        calibration_date: Date calibration was performed.
        next_due_date: Date next calibration is due.
        calibration_type: In-house or external calibration.
        performed_by: Person or organisation that performed calibration.
        certificate_reference: Calibration certificate reference.
        result: Calibration result (pass, fail, or limited).
        uncertainty: Measurement uncertainty statement.
    """

    calibration_date: date
    next_due_date: date
    calibration_type: str = Field(..., pattern="^(in_house|external)$")
    performed_by: str
    certificate_reference: str | None = None
    result: str = Field(..., pattern="^(pass|fail|limited)$")
    uncertainty: str | None = None
    reference_standards: str | None = None
    temperature: str | None = None
    humidity: str | None = None
    notes: str | None = None

class CalibrationResponse(BaseModel):
    """Schema for calibration data returned in API responses.

    Attributes:
        id: Calibration record UUID.
        equipment_id: Associated equipment UUID.
        calibration_date: Date calibration was performed.
        next_due_date: Next calibration due date.
        result: Calibration result.
        created_at: Record creation timestamp.
    """

    id: uuid.UUID
    equipment_id: uuid.UUID
    calibration_date: date
    next_due_date: date
    calibration_type: str
    performed_by: str
    certificate_reference: str | None
    result: str
    uncertainty: str | None
    created_at: datetime
    model_config = {"from_attributes": True}

class EquipmentCheckCreate(BaseModel):
    """Schema for recording an intermediate equipment check.

    Attributes:
        check_date: Date the check was performed.
        check_type: Type of check performed.
        result: Check result (pass or fail).
        measured_value: Measured value during the check.
        reference_value: Expected reference value.
        deviation: Deviation from reference.
        repeatability_std_dev: Repeatability standard deviation.
        limit_of_performance: Limit of performance value.
        minimum_mass: Minimum mass (for balances).
    """

    check_date: date
    check_type: str
    result: str = Field(..., pattern="^(pass|fail)$")
    measured_value: str | None = None
    reference_value: str | None = None
    deviation: str | None = None
    notes: str | None = None
    repeatability_std_dev: float | None = None
    limit_of_performance: float | None = None
    minimum_mass: float | None = None

class EquipmentCheckResponse(BaseModel):
    """Schema for equipment check data returned in API responses.

    Attributes:
        id: Check record UUID.
        equipment_id: Associated equipment UUID.
        check_date: Date the check was performed.
        check_type: Type of check.
        result: Check result.
        created_at: Record creation timestamp.
    """

    id: uuid.UUID
    equipment_id: uuid.UUID
    check_date: date
    check_type: str
    result: str
    measured_value: str | None
    reference_value: str | None
    deviation: str | None
    repeatability_std_dev: float | None
    limit_of_performance: float | None
    minimum_mass: float | None
    created_at: datetime
    model_config = {"from_attributes": True}
