"""Pydantic schemas for personnel, qualifications, training, and competence."""

import uuid
from datetime import date, datetime
from pydantic import BaseModel, Field

class PersonnelCreate(BaseModel):
    """Schema for creating a personnel record.

    Attributes:
        user_id: Associated user UUID.
        employee_id: Lab-assigned employee identifier.
        position: Job position or title.
        department: Department name.
        start_date: Employment start date.
    """

    user_id: uuid.UUID
    employee_id: str = Field(..., max_length=100)
    position: str
    department: str | None = None
    start_date: date

class PersonnelResponse(BaseModel):
    """Schema for personnel data returned in API responses.

    Attributes:
        id: Personnel record UUID.
        user_id: Associated user UUID.
        employee_id: Lab-assigned employee identifier.
        position: Job position.
        department: Department name.
        start_date: Employment start date.
        created_at: Record creation timestamp.
    """

    id: uuid.UUID
    user_id: uuid.UUID
    employee_id: str
    position: str
    department: str | None
    start_date: date
    created_at: datetime
    model_config = {"from_attributes": True}

class QualificationCreate(BaseModel):
    """Schema for recording a personnel qualification.

    Attributes:
        qualification_type: Type of qualification.
        title: Qualification title.
        issuing_body: Organisation that issued the qualification.
        date_obtained: Date the qualification was obtained.
        expiry_date: Optional expiry date.
        reference_number: Certificate or reference number.
    """

    qualification_type: str
    title: str
    issuing_body: str
    date_obtained: date
    expiry_date: date | None = None
    reference_number: str | None = None

class QualificationResponse(BaseModel):
    """Schema for qualification data returned in API responses.

    Attributes:
        id: Qualification record UUID.
        personnel_id: Associated personnel UUID.
        qualification_type: Type of qualification.
        title: Qualification title.
        issuing_body: Issuing organisation.
        date_obtained: Date obtained.
        expiry_date: Expiry date.
    """

    id: uuid.UUID
    personnel_id: uuid.UUID
    qualification_type: str
    title: str
    issuing_body: str
    date_obtained: date
    expiry_date: date | None
    model_config = {"from_attributes": True}

class TrainingRecordCreate(BaseModel):
    """Schema for recording a training event.

    Attributes:
        training_title: Title of the training.
        training_type: Internal, external, or on-the-job.
        provider: Training provider.
        date_completed: Date training was completed.
        assessment_result: Result of any assessment.
        notes: Additional notes.
    """

    training_title: str
    training_type: str = Field(..., pattern="^(internal|external|on_the_job)$")
    provider: str | None = None
    date_completed: date
    assessment_result: str | None = None
    notes: str | None = None

class CompetenceAssessmentCreate(BaseModel):
    """Schema for recording a competence assessment.

    Attributes:
        activity: Activity or skill assessed.
        method_reference: Associated test method reference.
        assessed_date: Date of assessment.
        assessed_by_id: UUID of the assessor.
        result: Assessment outcome (competent, not_yet_competent, requires_supervision).
        next_assessment_due: Date for next reassessment.
        notes: Additional notes.
    """

    activity: str
    method_reference: str | None = None
    assessed_date: date
    assessed_by_id: uuid.UUID
    result: str = Field(..., pattern="^(competent|not_yet_competent|requires_supervision)$")
    next_assessment_due: date | None = None
    notes: str | None = None
