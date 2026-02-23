"""Sample management API routes.

Provides endpoints for registering, listing, retrieving, and updating
laboratory samples, as well as managing their chain of custody records.
"""

import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from lims.database import get_db
from lims.api.auth import get_current_user
from lims.models.auth import User
from lims.models.sample import Sample, SampleStatus, ChainOfCustodyEvent
from lims.schemas.sample import (
    SampleCreate, SampleResponse, SampleUpdate,
    ChainOfCustodyCreate, ChainOfCustodyResponse,
)
from lims.services.audit_service import AuditService

router = APIRouter()

@router.post("/", response_model=SampleResponse, status_code=201)
async def create_sample(
    sample_in: SampleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Register a new laboratory sample.

    Creates the sample record, adds an initial chain-of-custody event,
    and logs an audit trail entry.

    Args:
        sample_in: Sample creation payload.
        db: Async database session.
        current_user: The authenticated user receiving the sample.

    Returns:
        The newly created SampleResponse.
    """
    sample = Sample(
        **sample_in.model_dump(),
        received_by=current_user.id,
        received_at=datetime.now(timezone.utc),
    )
    db.add(sample)
    await db.flush()
    
    # Initial chain of custody event
    coc = ChainOfCustodyEvent(
        sample_id=sample.id,
        to_person_id=current_user.id,
        action="received",
        location=sample_in.storage_location,
        seal_status=getattr(sample, 'seal_status', None),
    )
    db.add(coc)
    
    audit = AuditService(db)
    await audit.log_event(
        "sample_registered", str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
        "sample", str(sample.id), "create",
        new_value=sample_in.model_dump_json(),
    )
    
    return sample

@router.get("/", response_model=list[SampleResponse])
async def list_samples(
    status: str | None = None,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List samples with optional status filtering and pagination.

    Args:
        status: Optional sample status to filter by.
        limit: Maximum number of results (default 50, max 200).
        offset: Number of results to skip.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of SampleResponse objects.
    """
    stmt = select(Sample).where(Sample.is_deleted == False)
    if status:
        stmt = stmt.where(Sample.status == status)
    stmt = stmt.order_by(Sample.created_at.desc()).limit(limit).offset(offset)
    result = await db.execute(stmt)
    return list(result.scalars().all())

@router.get("/{sample_id}", response_model=SampleResponse)
async def get_sample(
    sample_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve a single sample by its ID.

    Args:
        sample_id: UUID of the sample to retrieve.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        The matching SampleResponse.

    Raises:
        HTTPException: 404 if the sample does not exist or is deleted.
    """
    result = await db.execute(select(Sample).where(Sample.id == sample_id, Sample.is_deleted == False))
    sample = result.scalar_one_or_none()
    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")
    return sample

@router.patch("/{sample_id}", response_model=SampleResponse)
async def update_sample(
    sample_id: uuid.UUID,
    update: SampleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Partially update a sample record.

    Args:
        sample_id: UUID of the sample to update.
        update: Fields to update (only provided fields are changed).
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        The updated SampleResponse.

    Raises:
        HTTPException: 404 if the sample does not exist or is deleted.
    """
    result = await db.execute(select(Sample).where(Sample.id == sample_id, Sample.is_deleted == False))
    sample = result.scalar_one_or_none()
    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")
    
    import json
    previous = json.dumps({"status": sample.status.value if sample.status else None, "storage_location": sample.storage_location})
    
    update_data = update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(sample, field, value)
    
    audit = AuditService(db)
    await audit.log_event(
        "sample_updated", str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
        "sample", str(sample_id), "update",
        previous_value=previous,
        new_value=json.dumps(update_data),
        reason="Sample record updated",
    )
    
    return sample

@router.get("/{sample_id}/chain-of-custody", response_model=list[ChainOfCustodyResponse])
async def get_chain_of_custody(
    sample_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve the chain-of-custody history for a sample.

    Args:
        sample_id: UUID of the sample.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of ChainOfCustodyResponse events ordered by time ascending.
    """
    result = await db.execute(
        select(ChainOfCustodyEvent)
        .where(ChainOfCustodyEvent.sample_id == sample_id)
        .order_by(ChainOfCustodyEvent.event_time.asc())
    )
    return list(result.scalars().all())

@router.post("/{sample_id}/chain-of-custody", response_model=ChainOfCustodyResponse, status_code=201)
async def add_custody_event(
    sample_id: uuid.UUID,
    event_in: ChainOfCustodyCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Record a new chain-of-custody event for a sample.

    Args:
        sample_id: UUID of the sample.
        event_in: Custody event payload (recipient, action, location, etc.).
        db: Async database session.
        current_user: The authenticated user initiating the transfer.

    Returns:
        The newly created ChainOfCustodyResponse.

    Raises:
        HTTPException: 404 if the sample does not exist.
    """
    # Verify sample exists
    result = await db.execute(select(Sample).where(Sample.id == sample_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Sample not found")
    
    coc = ChainOfCustodyEvent(
        sample_id=sample_id,
        from_person_id=current_user.id,
        to_person_id=event_in.to_person_id,
        action=event_in.action,
        location=event_in.location,
        seal_status=event_in.seal_status,
        notes=event_in.notes,
    )
    db.add(coc)
    await db.flush()
    
    audit = AuditService(db)
    await audit.log_event(
        "chain_of_custody_updated", str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
        "sample", str(sample_id), "transfer",
        new_value=event_in.model_dump_json(),
    )
    
    return coc
