"""Pydantic schemas for reports, approvals, amendments, and conformity statements."""

import uuid
from datetime import datetime
from pydantic import BaseModel, Field

class ReportCreate(BaseModel):
    """Schema for creating a new report.

    Attributes:
        report_number: Lab-assigned report number.
        report_type: Type of report (test, calibration, etc.).
        title: Report title.
        sample_id: Associated sample UUID.
        test_request_id: Associated test request UUID.
        content_markdown: Report content in Markdown format.
        is_nata_endorsed: Whether the report carries NATA endorsement.
        contains_non_accredited: Whether the report includes non-accredited results.
    """

    report_number: str = Field(..., max_length=100)
    report_type: str = Field(..., pattern="^(test|calibration|sampling|software_test|forensic)$")
    title: str
    sample_id: uuid.UUID | None = None
    test_request_id: uuid.UUID | None = None
    content_markdown: str | None = None
    is_nata_endorsed: bool = False
    contains_non_accredited: bool = False

class ReportResponse(BaseModel):
    """Schema for report data returned in API responses.

    Attributes:
        id: Report UUID.
        report_number: Lab-assigned report number.
        report_type: Type of report.
        status: Current report status.
        title: Report title.
        is_nata_endorsed: Whether the report carries NATA endorsement.
        prepared_by_id: UUID of the preparer.
        approved_by_id: UUID of the approving signatory.
        approved_at: Approval timestamp.
        released_at: Release timestamp.
        created_at: Record creation timestamp.
    """

    id: uuid.UUID
    report_number: str
    report_type: str
    status: str
    title: str
    sample_id: uuid.UUID | None
    is_nata_endorsed: bool
    contains_non_accredited: bool
    prepared_by_id: uuid.UUID
    approved_by_id: uuid.UUID | None
    approved_at: datetime | None
    released_at: datetime | None
    total_pages: int | None
    created_at: datetime
    model_config = {"from_attributes": True}

class ReportApprove(BaseModel):
    """Approval by authorised signatory."""
    pass

class ReportAmend(BaseModel):
    """Schema for amending a released report.

    Attributes:
        content_markdown: Updated report content.
        change_reason: Reason for the amendment.
    """

    content_markdown: str
    change_reason: str = Field(..., min_length=1)

class ConformityStatementCreate(BaseModel):
    """Schema for creating a statement of conformity.

    Attributes:
        specification_id: Specification identifier.
        specification_limits: Specification limit values.
        measured_value: Measured result value.
        uncertainty: Measurement uncertainty.
        decision_rule: Decision rule applied.
        decision_rule_description: Description of the decision rule.
        conformity_result: Conformity determination.
        is_regulatory: Whether a regulatory requirement applies.
    """

    specification_id: str
    specification_limits: str
    measured_value: str
    uncertainty: str
    decision_rule: str
    decision_rule_description: str
    conformity_result: str = Field(..., pattern="^(conforms|does_not_conform|unable_to_determine)$")
    is_regulatory: bool = False
