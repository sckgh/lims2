"""Pydantic schemas for sample registration and chain-of-custody."""

import uuid
from datetime import datetime
from pydantic import BaseModel, Field

class SampleCreate(BaseModel):
    """Schema for registering a new sample.

    Attributes:
        sample_id: Lab-assigned sample identifier.
        description: Sample description.
        customer_name: Name of the customer.
        customer_reference: Optional customer reference number.
        condition_on_receipt: Condition when received.
        storage_location: Where the sample is stored.
        storage_conditions: Required storage conditions.
        is_forensic: Whether this is a forensic sample.
        case_number: Associated forensic case number.
    """

    sample_id: str = Field(..., max_length=100)
    description: str
    customer_name: str = Field(..., max_length=255)
    customer_reference: str | None = None
    condition_on_receipt: str | None = None
    storage_location: str | None = None
    storage_conditions: str | None = None
    is_forensic: bool = False
    case_number: str | None = None

class SampleResponse(BaseModel):
    """Schema for sample data returned in API responses.

    Attributes:
        id: Internal UUID.
        sample_id: Lab-assigned sample identifier.
        description: Sample description.
        status: Current sample status.
        customer_name: Customer name.
        received_by: UUID of the receiving user.
        received_at: Timestamp of receipt.
        is_forensic: Whether this is a forensic sample.
        created_at: Record creation timestamp.
    """

    id: uuid.UUID
    sample_id: str
    description: str
    status: str
    customer_name: str
    customer_reference: str | None
    received_by: uuid.UUID
    received_at: datetime
    condition_on_receipt: str | None
    storage_location: str | None
    is_forensic: bool
    case_number: str | None
    created_at: datetime
    model_config = {"from_attributes": True}

class SampleUpdate(BaseModel):
    """Schema for partially updating a sample.

    Attributes:
        description: Updated description.
        status: Updated status.
        storage_location: Updated storage location.
        storage_conditions: Updated storage conditions.
    """

    description: str | None = None
    status: str | None = None
    storage_location: str | None = None
    storage_conditions: str | None = None

class ChainOfCustodyCreate(BaseModel):
    """Schema for recording a chain-of-custody event.

    Attributes:
        to_person_id: UUID of the person receiving custody.
        action: Custody action (e.g. received, transferred, disposed).
        location: Location of the event.
        seal_status: Status of the sample seal.
        notes: Additional notes.
    """

    to_person_id: uuid.UUID
    action: str = Field(..., pattern="^(received|transferred|stored|retrieved|sealed|unsealed|disposed)$")
    location: str | None = None
    seal_status: str | None = None
    notes: str | None = None

class ChainOfCustodyResponse(BaseModel):
    """Schema for chain-of-custody data returned in API responses.

    Attributes:
        id: Event UUID.
        sample_id: Associated sample UUID.
        event_time: When the event occurred.
        from_person_id: UUID of the person releasing custody.
        to_person_id: UUID of the person receiving custody.
        action: Custody action performed.
    """

    id: uuid.UUID
    sample_id: uuid.UUID
    event_time: datetime
    from_person_id: uuid.UUID | None
    to_person_id: uuid.UUID
    action: str
    location: str | None
    seal_status: str | None
    notes: str | None
    model_config = {"from_attributes": True}
