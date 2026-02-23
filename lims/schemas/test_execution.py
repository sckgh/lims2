"""Pydantic schemas for test requests, results, and method references."""

import uuid
from datetime import datetime
from pydantic import BaseModel, Field

class TestRequestCreate(BaseModel):
    """Schema for creating a new test request.

    Attributes:
        request_id: Lab-assigned request identifier.
        sample_id: UUID of the sample to test.
        method_id: UUID of the test method to use.
        priority: Request priority (default ``normal``).
    """

    request_id: str = Field(..., max_length=100)
    sample_id: uuid.UUID
    method_id: uuid.UUID
    priority: str = "normal"

class TestRequestResponse(BaseModel):
    """Schema for test request data returned in API responses.

    Attributes:
        id: Internal UUID.
        request_id: Lab-assigned request identifier.
        sample_id: Associated sample UUID.
        method_id: Associated method UUID.
        status: Current request status.
        assigned_to_id: UUID of the assigned analyst.
        created_at: Record creation timestamp.
    """

    id: uuid.UUID
    request_id: str
    sample_id: uuid.UUID
    method_id: uuid.UUID
    status: str
    priority: str
    assigned_to_id: uuid.UUID | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
    model_config = {"from_attributes": True}

class TestResultCreate(BaseModel):
    """Schema for recording a test result.

    Attributes:
        parameter: Measured parameter name.
        value: Measured value.
        unit: Unit of measurement.
        uncertainty: Measurement uncertainty.
        specification: Specification limit.
        pass_fail: Pass/fail determination.
        equipment_ids: Equipment used during testing.
        is_accredited: Whether the result is under accreditation scope.
    """

    parameter: str
    value: str
    unit: str
    uncertainty: str | None = None
    specification: str | None = None
    pass_fail: str | None = None
    equipment_ids: list[str] | None = None
    is_accredited: bool = True

class TestResultResponse(BaseModel):
    """Schema for test result data returned in API responses.

    Attributes:
        id: Result UUID.
        test_request_id: Associated test request UUID.
        parameter: Measured parameter name.
        value: Measured value.
        unit: Unit of measurement.
        recorded_by_id: UUID of the recording analyst.
        reviewed_by_id: UUID of the reviewer.
        is_rejected: Whether the result has been rejected.
        is_accredited: Whether the result is under accreditation scope.
        created_at: Record creation timestamp.
    """

    id: uuid.UUID
    test_request_id: uuid.UUID
    parameter: str
    value: str
    unit: str
    uncertainty: str | None
    specification: str | None
    pass_fail: str | None
    recorded_by_id: uuid.UUID
    reviewed_by_id: uuid.UUID | None
    is_rejected: bool
    rejection_reason: str | None
    is_accredited: bool
    created_at: datetime
    model_config = {"from_attributes": True}

class MethodReferenceCreate(BaseModel):
    """Schema for creating a test method reference.

    Attributes:
        method_id: Lab-assigned method identifier.
        title: Method title.
        version: Method version.
        standard_reference: Associated standard (e.g. AS/ISO).
        method_type: Standard or in-house method.
        is_accredited: Whether the method is accredited.
    """

    method_id: str = Field(..., max_length=100)
    title: str
    version: str
    standard_reference: str | None = None
    method_type: str = Field(..., pattern="^(standard|in_house)$")
    is_accredited: bool = True

class MethodReferenceResponse(BaseModel):
    """Schema for method reference data returned in API responses.

    Attributes:
        id: Method UUID.
        method_id: Lab-assigned method identifier.
        title: Method title.
        version: Method version.
        method_type: Standard or in-house.
        is_accredited: Whether the method is accredited.
        validation_status: Current validation status.
        created_at: Record creation timestamp.
    """

    id: uuid.UUID
    method_id: str
    title: str
    version: str
    standard_reference: str | None
    method_type: str
    is_accredited: bool
    validation_status: str
    created_at: datetime
    model_config = {"from_attributes": True}
