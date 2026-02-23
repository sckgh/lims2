"""Pydantic schemas for proficiency testing management."""

import uuid
from datetime import date, datetime
from pydantic import BaseModel, Field


class PTRoundCreate(BaseModel):
    """Schema for registering a new PT round.

    Attributes:
        round_id: Human-readable round identifier.
        provider: PT provider name.
        program_name: Program name.
        scope_area: Laboratory scope area covered.
        registration_date: Date of registration.
        due_date: Results submission deadline.
        coordinator_id: Optional coordinator user ID.
    """
    round_id: str = Field(..., max_length=100)
    provider: str = Field(..., max_length=255)
    program_name: str = Field(..., max_length=255)
    scope_area: str = Field(..., max_length=255)
    registration_date: date
    due_date: date | None = None
    coordinator_id: uuid.UUID | None = None


class PTRoundResponse(BaseModel):
    """Schema for PT round data in API responses.

    Attributes:
        id: Internal UUID.
        round_id: Human-readable identifier.
        provider: PT provider.
        program_name: Program name.
        scope_area: Scope area.
        status: Current status.
        registration_date: Registration date.
        due_date: Submission deadline.
        created_at: Record creation timestamp.
    """
    id: uuid.UUID
    round_id: str
    provider: str
    program_name: str
    scope_area: str
    status: str
    registration_date: date
    sample_received_date: date | None
    due_date: date | None
    results_submitted_date: date | None
    report_received_date: date | None
    coordinator_id: uuid.UUID | None
    created_at: datetime
    model_config = {"from_attributes": True}


class PTResultCreate(BaseModel):
    """Schema for recording a PT result.

    Attributes:
        parameter: Tested parameter name.
        lab_value: Laboratory's reported value.
        lab_uncertainty: Reported measurement uncertainty.
        assigned_value: Reference value from PT provider.
        z_score: Calculated z-score.
        en_number: En number if applicable.
        outcome: Performance classification.
        method_id: Method used.
        analyst_id: Analyst who performed the test.
    """
    parameter: str = Field(..., max_length=255)
    lab_value: str = Field(..., max_length=100)
    lab_uncertainty: str | None = None
    assigned_value: str | None = None
    z_score: float | None = None
    en_number: float | None = None
    outcome: str | None = Field(None, pattern="^(satisfactory|questionable|unsatisfactory)$")
    method_id: uuid.UUID | None = None
    analyst_id: uuid.UUID | None = None


class PTResultResponse(BaseModel):
    """Schema for PT result data in API responses.

    Attributes:
        id: Internal UUID.
        round_id: Parent round UUID.
        parameter: Tested parameter.
        lab_value: Lab's value.
        z_score: Z-score.
        outcome: Performance classification.
    """
    id: uuid.UUID
    round_id: uuid.UUID
    parameter: str
    lab_value: str
    lab_uncertainty: str | None
    assigned_value: str | None
    z_score: float | None
    en_number: float | None
    outcome: str | None
    method_id: uuid.UUID | None
    analyst_id: uuid.UUID | None
    corrective_action_notes: str | None
    created_at: datetime
    model_config = {"from_attributes": True}


class ScopeComplianceResponse(BaseModel):
    """Schema for PT scope compliance status.

    Attributes:
        scope_area: Laboratory scope area.
        last_participation_date: Date of last PT participation.
        is_compliant: Whether within NATA 2-year requirement.
        days_since_last: Days since last participation.
    """
    scope_area: str
    last_participation_date: str | None
    is_compliant: bool
    days_since_last: int | None
