"""Pydantic schemas for the immutable audit trail."""

import uuid
from datetime import datetime
from pydantic import BaseModel

class AuditEventResponse(BaseModel):
    """Schema for audit event data returned in API responses.

    Attributes:
        id: Event UUID.
        timestamp: When the event occurred.
        event_type: Category of the event.
        actor_id: Identifier of the user who performed the action.
        actor_role: Role of the actor at the time of the event.
        resource_type: Type of resource affected.
        resource_id: Identifier of the affected resource.
        action: Action performed.
        previous_value: Value before the change.
        new_value: Value after the change.
        correlation_id: Request correlation identifier.
        digital_signature: Cryptographic signature of the event.
        chain_hash: Hash linking this event to the previous one.
    """

    id: uuid.UUID
    timestamp: datetime
    event_type: str
    actor_id: str
    actor_role: str
    resource_type: str
    resource_id: str
    action: str
    previous_value: str | None
    new_value: str | None
    reason: str | None
    correlation_id: str
    digital_signature: str
    chain_hash: str
    model_config = {"from_attributes": True}

class AuditQuery(BaseModel):
    """Schema for querying audit trail events.

    Attributes:
        resource_type: Filter by resource type.
        resource_id: Filter by resource identifier.
        actor_id: Filter by actor identifier.
        event_type: Filter by event type.
        start_date: Start of date range filter.
        end_date: End of date range filter.
        limit: Maximum number of results to return.
        offset: Number of results to skip for pagination.
    """

    resource_type: str | None = None
    resource_id: str | None = None
    actor_id: str | None = None
    event_type: str | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
    limit: int = 50
    offset: int = 0
