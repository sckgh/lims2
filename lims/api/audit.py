"""Audit trail API routes.

Provides endpoints for querying the immutable audit trail and verifying
the integrity of the cryptographic hash chain.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from lims.database import get_db
from lims.api.auth import get_current_user
from lims.models.auth import User
from lims.schemas.audit import AuditEventResponse, AuditQuery
from lims.services.audit_service import AuditService

router = APIRouter()

@router.get("/", response_model=list[AuditEventResponse])
async def query_audit_trail(
    resource_type: str | None = None,
    resource_id: str | None = None,
    actor_id: str | None = None,
    event_type: str | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Query the audit trail with optional filters.

    Args:
        resource_type: Filter by resource type (e.g. "sample", "report").
        resource_id: Filter by specific resource UUID.
        actor_id: Filter by the actor who performed the action.
        event_type: Filter by event type (e.g. "sample_registered").
        start_date: Include events on or after this datetime.
        end_date: Include events on or before this datetime.
        limit: Maximum number of results (default 50, max 200).
        offset: Number of results to skip.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of AuditEventResponse objects.
    """
    audit = AuditService(db)
    events = await audit.query_events(
        resource_type=resource_type, resource_id=resource_id,
        actor_id=actor_id, event_type=event_type,
        start_date=start_date, end_date=end_date,
        limit=limit, offset=offset,
    )
    return events

@router.get("/verify-integrity")
async def verify_chain_integrity(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Verify the integrity of the audit trail hash chain.

    Checks that no audit events have been tampered with by validating
    the cryptographic hash chain.

    Args:
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A dict with chain_valid (bool), events_checked (int), and
        error (str or None).
    """
    audit = AuditService(db)
    is_valid, count, error = await audit.verify_chain_integrity()
    return {
        "chain_valid": is_valid,
        "events_checked": count,
        "error": error or None,
    }
