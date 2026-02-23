"""Nonconformance and CAPA management API routes.

Provides endpoints for raising, investigating, and closing nonconformances,
as well as managing corrective and preventive actions.
"""

import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from lims.database import get_db
from lims.api.auth import get_current_user
from lims.models.auth import User
from lims.models.nonconformance import Nonconformance, NonconformanceSeverity, CorrectiveAction
from lims.schemas.nonconformance import (
    NonconformanceCreate, NonconformanceResponse, RootCauseUpdate,
    CorrectiveActionCreate, CorrectiveActionResponse, EffectivenessVerification,
)
from lims.services.nonconformance_service import NonconformanceService

router = APIRouter()


@router.post("/", response_model=NonconformanceResponse, status_code=201)
async def raise_nonconformance(
    nc_in: NonconformanceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Raise a new nonconformance record.

    Args:
        nc_in: Nonconformance creation payload.
        db: Async database session.
        current_user: The authenticated user raising the NC.

    Returns:
        The newly created NonconformanceResponse.
    """
    svc = NonconformanceService(db)
    nc = await svc.raise_nonconformance(
        nc_number=nc_in.nc_number,
        title=nc_in.title,
        description=nc_in.description,
        severity=NonconformanceSeverity(nc_in.severity),
        source=nc_in.source,
        raised_by_id=current_user.id,
        related_sample_id=nc_in.related_sample_id,
        related_equipment_id=nc_in.related_equipment_id,
        immediate_action=nc_in.immediate_action,
    )
    return nc


@router.get("/overdue-actions", response_model=list[CorrectiveActionResponse])
async def list_overdue_actions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List corrective actions that are past their due date.

    Args:
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of overdue CorrectiveActionResponse objects.
    """
    svc = NonconformanceService(db)
    return await svc.get_overdue_actions()


@router.get("/", response_model=list[NonconformanceResponse])
async def list_nonconformances(
    status: str | None = None,
    source: str | None = None,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List nonconformances with optional filtering and pagination.

    Args:
        status: Optional status filter.
        source: Optional source filter.
        limit: Maximum number of results (default 50, max 200).
        offset: Number of results to skip.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of NonconformanceResponse objects.
    """
    stmt = select(Nonconformance).where(Nonconformance.is_deleted == False)
    if status:
        stmt = stmt.where(Nonconformance.status == status)
    if source:
        stmt = stmt.where(Nonconformance.source == source)
    stmt = stmt.order_by(Nonconformance.raised_date.desc()).limit(limit).offset(offset)
    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.get("/{nc_id}", response_model=NonconformanceResponse)
async def get_nonconformance(
    nc_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve a single nonconformance by its ID.

    Args:
        nc_id: UUID of the nonconformance.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        The matching NonconformanceResponse.

    Raises:
        HTTPException: 404 if the nonconformance does not exist.
    """
    result = await db.execute(
        select(Nonconformance).where(Nonconformance.id == nc_id, Nonconformance.is_deleted == False)
    )
    nc = result.scalar_one_or_none()
    if not nc:
        raise HTTPException(status_code=404, detail="Nonconformance not found")
    return nc


@router.post("/{nc_id}/root-cause", response_model=NonconformanceResponse)
async def record_root_cause(
    nc_id: uuid.UUID,
    body: RootCauseUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Record root cause analysis for a nonconformance.

    Args:
        nc_id: UUID of the nonconformance.
        body: Root cause and impact assessment payload.
        db: Async database session.
        current_user: The authenticated user performing the analysis.

    Returns:
        The updated NonconformanceResponse.

    Raises:
        HTTPException: 404 if the nonconformance is not found.
    """
    svc = NonconformanceService(db)
    try:
        nc = await svc.record_root_cause(
            nc_id=nc_id,
            root_cause=body.root_cause,
            impact_assessment=body.impact_assessment,
            actor_id=str(current_user.id),
            actor_role=current_user.roles[0].name if current_user.roles else "user",
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return nc


@router.post("/{nc_id}/actions", response_model=CorrectiveActionResponse, status_code=201)
async def add_corrective_action(
    nc_id: uuid.UUID,
    action_in: CorrectiveActionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add a corrective or preventive action to a nonconformance.

    Args:
        nc_id: UUID of the parent nonconformance.
        action_in: Corrective action creation payload.
        db: Async database session.
        current_user: The authenticated user adding the action.

    Returns:
        The newly created CorrectiveActionResponse.
    """
    svc = NonconformanceService(db)
    ca = await svc.add_corrective_action(
        nc_id=nc_id,
        action_type=action_in.action_type,
        description=action_in.description,
        assigned_to_id=action_in.assigned_to_id,
        due_date=action_in.due_date,
        actor_id=str(current_user.id),
        actor_role=current_user.roles[0].name if current_user.roles else "user",
    )
    return ca


@router.get("/{nc_id}/actions", response_model=list[CorrectiveActionResponse])
async def list_corrective_actions(
    nc_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List corrective actions for a nonconformance.

    Args:
        nc_id: UUID of the parent nonconformance.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of CorrectiveActionResponse objects.
    """
    result = await db.execute(
        select(CorrectiveAction)
        .where(CorrectiveAction.nonconformance_id == nc_id)
        .order_by(CorrectiveAction.created_at.asc())
    )
    return list(result.scalars().all())


@router.post("/actions/{action_id}/verify", response_model=CorrectiveActionResponse)
async def verify_effectiveness(
    action_id: uuid.UUID,
    body: EffectivenessVerification,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Verify the effectiveness of a corrective action.

    Args:
        action_id: UUID of the corrective action.
        body: Verification notes and effectiveness flag.
        db: Async database session.
        current_user: The authenticated user performing verification.

    Returns:
        The updated CorrectiveActionResponse.

    Raises:
        HTTPException: 404 if the corrective action is not found.
    """
    svc = NonconformanceService(db)
    try:
        ca = await svc.verify_effectiveness(
            ca_id=action_id,
            notes=body.notes,
            effective=body.effective,
            actor_id=str(current_user.id),
            actor_role=current_user.roles[0].name if current_user.roles else "user",
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return ca


@router.post("/{nc_id}/close", response_model=NonconformanceResponse)
async def close_nonconformance(
    nc_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Close a nonconformance after all actions are verified.

    Args:
        nc_id: UUID of the nonconformance to close.
        db: Async database session.
        current_user: The authenticated user closing the NC.

    Returns:
        The closed NonconformanceResponse.

    Raises:
        HTTPException: 404 if not found, 400 if unverified actions remain.
    """
    svc = NonconformanceService(db)
    try:
        nc = await svc.close_nonconformance(
            nc_id=nc_id,
            actor_id=str(current_user.id),
            actor_role=current_user.roles[0].name if current_user.roles else "user",
        )
    except ValueError as e:
        detail = str(e)
        status_code = 400 if "Cannot close" in detail else 404
        raise HTTPException(status_code=status_code, detail=detail)
    return nc
