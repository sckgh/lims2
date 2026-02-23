"""Proficiency testing management API routes.

Provides endpoints for registering PT rounds, recording results,
checking scope compliance, and listing unsatisfactory results.
"""

import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from lims.database import get_db
from lims.api.auth import get_current_user
from lims.models.auth import User
from lims.models.proficiency_testing import ProficiencyTestRound, ProficiencyTestResult, PTOutcome
from lims.schemas.proficiency_testing import (
    PTRoundCreate, PTRoundResponse,
    PTResultCreate, PTResultResponse,
    ScopeComplianceResponse,
)
from lims.services.proficiency_testing_service import ProficiencyTestingService

router = APIRouter()


@router.post("/", response_model=PTRoundResponse, status_code=201)
async def register_round(
    round_in: PTRoundCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Register participation in a new PT round.

    Args:
        round_in: PT round creation payload.
        db: Async database session.
        current_user: The authenticated user registering the round.

    Returns:
        The newly created PTRoundResponse.
    """
    svc = ProficiencyTestingService(db)
    pt_round = await svc.register_round(
        round_id=round_in.round_id,
        provider=round_in.provider,
        program_name=round_in.program_name,
        scope_area=round_in.scope_area,
        registration_date=round_in.registration_date,
        coordinator_id=round_in.coordinator_id,
        due_date=round_in.due_date,
        actor_id=str(current_user.id),
        actor_role=current_user.roles[0].name if current_user.roles else "user",
    )
    return pt_round


@router.get("/compliance/check", response_model=list[ScopeComplianceResponse])
async def check_scope_compliance(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Check all scope areas for NATA PT compliance.

    Args:
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of ScopeComplianceResponse objects.
    """
    svc = ProficiencyTestingService(db)
    return await svc.check_scope_compliance()


@router.get("/results/unsatisfactory", response_model=list[PTResultResponse])
async def list_unsatisfactory_results(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all unsatisfactory PT results requiring follow-up.

    Args:
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of unsatisfactory PTResultResponse objects.
    """
    svc = ProficiencyTestingService(db)
    return await svc.get_unsatisfactory_results()


@router.get("/", response_model=list[PTRoundResponse])
async def list_rounds(
    scope_area: str | None = None,
    status: str | None = None,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List PT rounds with optional filtering and pagination.

    Args:
        scope_area: Optional scope area filter.
        status: Optional status filter.
        limit: Maximum number of results (default 50, max 200).
        offset: Number of results to skip.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of PTRoundResponse objects.
    """
    stmt = select(ProficiencyTestRound).where(ProficiencyTestRound.is_deleted == False)
    if scope_area:
        stmt = stmt.where(ProficiencyTestRound.scope_area == scope_area)
    if status:
        stmt = stmt.where(ProficiencyTestRound.status == status)
    stmt = stmt.order_by(ProficiencyTestRound.registration_date.desc()).limit(limit).offset(offset)
    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.get("/{round_id}", response_model=PTRoundResponse)
async def get_round(
    round_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve a single PT round by its ID.

    Args:
        round_id: UUID of the PT round.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        The matching PTRoundResponse.

    Raises:
        HTTPException: 404 if the round does not exist.
    """
    result = await db.execute(
        select(ProficiencyTestRound).where(
            ProficiencyTestRound.id == round_id, ProficiencyTestRound.is_deleted == False
        )
    )
    pt_round = result.scalar_one_or_none()
    if not pt_round:
        raise HTTPException(status_code=404, detail="PT round not found")
    return pt_round


@router.post("/{round_id}/results", response_model=PTResultResponse, status_code=201)
async def record_result(
    round_id: uuid.UUID,
    result_in: PTResultCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Record a result for a PT round.

    Args:
        round_id: UUID of the PT round.
        result_in: PT result creation payload.
        db: Async database session.
        current_user: The authenticated user recording the result.

    Returns:
        The newly created PTResultResponse.
    """
    svc = ProficiencyTestingService(db)
    pt_result = await svc.record_result(
        round_uuid=round_id,
        parameter=result_in.parameter,
        lab_value=result_in.lab_value,
        lab_uncertainty=result_in.lab_uncertainty,
        assigned_value=result_in.assigned_value,
        z_score=result_in.z_score,
        outcome=PTOutcome(result_in.outcome) if result_in.outcome else None,
        method_id=result_in.method_id,
        analyst_id=result_in.analyst_id,
        actor_id=str(current_user.id),
        actor_role=current_user.roles[0].name if current_user.roles else "user",
    )
    return pt_result


@router.get("/{round_id}/results", response_model=list[PTResultResponse])
async def list_results(
    round_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List results for a PT round.

    Args:
        round_id: UUID of the PT round.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of PTResultResponse objects.
    """
    result = await db.execute(
        select(ProficiencyTestResult)
        .where(ProficiencyTestResult.round_id == round_id)
        .order_by(ProficiencyTestResult.created_at.asc())
    )
    return list(result.scalars().all())
