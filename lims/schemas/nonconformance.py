"""Pydantic schemas for nonconformance and corrective action management."""

import uuid
from datetime import datetime, date
from pydantic import BaseModel, Field


class NonconformanceCreate(BaseModel):
    """Schema for raising a new nonconformance.

    Attributes:
        nc_number: Human-readable NC identifier.
        title: Brief title.
        description: Detailed description.
        severity: Severity level (minor, major, critical).
        source: Origin (audit, customer_complaint, internal, proficiency_testing).
        related_sample_id: Optional related sample.
        related_equipment_id: Optional related equipment.
        immediate_action: Any immediate containment action.
    """
    nc_number: str = Field(..., max_length=100)
    title: str = Field(..., max_length=500)
    description: str
    severity: str = Field(..., pattern="^(minor|major|critical)$")
    source: str = Field(..., max_length=100)
    related_sample_id: uuid.UUID | None = None
    related_equipment_id: uuid.UUID | None = None
    immediate_action: str | None = None


class NonconformanceResponse(BaseModel):
    """Schema for nonconformance data in API responses.

    Attributes:
        id: Internal UUID.
        nc_number: Human-readable identifier.
        title: Brief title.
        severity: Severity level.
        status: Current lifecycle status.
        source: Origin.
        raised_by_id: User who raised it.
        raised_date: When it was raised.
        root_cause: Root cause analysis (if recorded).
        closed_date: When closed (if applicable).
        created_at: Record creation timestamp.
    """
    id: uuid.UUID
    nc_number: str
    title: str
    description: str
    severity: str
    status: str
    source: str
    raised_by_id: uuid.UUID
    raised_date: datetime
    assigned_to_id: uuid.UUID | None
    related_sample_id: uuid.UUID | None
    related_equipment_id: uuid.UUID | None
    root_cause: str | None
    impact_assessment: str | None
    immediate_action: str | None
    closed_date: datetime | None
    closed_by_id: uuid.UUID | None
    created_at: datetime
    model_config = {"from_attributes": True}


class RootCauseUpdate(BaseModel):
    """Schema for recording root cause analysis.

    Attributes:
        root_cause: Root cause analysis text.
        impact_assessment: Impact assessment text.
    """
    root_cause: str
    impact_assessment: str


class CorrectiveActionCreate(BaseModel):
    """Schema for adding a corrective or preventive action.

    Attributes:
        action_type: Type (corrective or preventive).
        description: Action description.
        assigned_to_id: User responsible.
        due_date: Target completion date.
    """
    action_type: str = Field(..., pattern="^(corrective|preventive)$")
    description: str
    assigned_to_id: uuid.UUID
    due_date: date


class CorrectiveActionResponse(BaseModel):
    """Schema for corrective action data in API responses.

    Attributes:
        id: Internal UUID.
        nonconformance_id: Parent NC UUID.
        action_type: corrective or preventive.
        description: Action details.
        assigned_to_id: Responsible user.
        due_date: Target date.
        completed_date: Actual completion date.
        effectiveness_verified: Whether verified effective.
    """
    id: uuid.UUID
    nonconformance_id: uuid.UUID
    action_type: str
    description: str
    assigned_to_id: uuid.UUID
    due_date: date
    completed_date: date | None
    verification_notes: str | None
    effectiveness_verified: bool
    created_at: datetime
    model_config = {"from_attributes": True}


class EffectivenessVerification(BaseModel):
    """Schema for verifying corrective action effectiveness.

    Attributes:
        notes: Verification notes.
        effective: Whether the action was effective.
    """
    notes: str
    effective: bool
