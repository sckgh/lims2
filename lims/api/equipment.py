"""Equipment management API routes.

Provides endpoints for registering laboratory equipment, recording
calibrations, and logging routine equipment checks.
"""

import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from lims.database import get_db
from lims.api.auth import get_current_user
from lims.models.auth import User
from lims.models.equipment import Equipment, EquipmentStatus, Calibration, EquipmentCheck
from lims.schemas.equipment import (
    EquipmentCreate, EquipmentResponse, EquipmentUpdate,
    CalibrationCreate, CalibrationResponse,
    EquipmentCheckCreate, EquipmentCheckResponse,
)
from lims.services.audit_service import AuditService
from lims.services.equipment_service import EquipmentService

router = APIRouter()

@router.post("/", response_model=EquipmentResponse, status_code=201)
async def create_equipment(
    eq_in: EquipmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Register a new piece of laboratory equipment.

    Args:
        eq_in: Equipment creation payload.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        The newly created EquipmentResponse.
    """
    eq = Equipment(**eq_in.model_dump())
    db.add(eq)
    await db.flush()
    
    audit = AuditService(db)
    await audit.log_event(
        "equipment_registered", str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
        "equipment", str(eq.id), "create",
        new_value=eq_in.model_dump_json(),
    )
    return eq

@router.get("/", response_model=list[EquipmentResponse])
async def list_equipment(
    status: str | None = None,
    equipment_type: str | None = None,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List equipment with optional status and type filtering.

    Args:
        status: Optional equipment status to filter by.
        equipment_type: Optional equipment type to filter by.
        limit: Maximum number of results (default 50, max 200).
        offset: Number of results to skip.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of EquipmentResponse objects.
    """
    stmt = select(Equipment).where(Equipment.is_deleted == False)
    if status:
        stmt = stmt.where(Equipment.status == status)
    if equipment_type:
        stmt = stmt.where(Equipment.equipment_type == equipment_type)
    stmt = stmt.order_by(Equipment.equipment_id).limit(limit).offset(offset)
    result = await db.execute(stmt)
    return list(result.scalars().all())

@router.get("/scheduling/overdue", response_model=list[EquipmentResponse])
async def get_overdue_calibrations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all equipment with overdue calibrations.

    Args:
        db: Database session.
        current_user: Authenticated user.

    Returns:
        List of equipment past their calibration due date.
    """
    service = EquipmentService(db)
    return await service.get_overdue_calibrations()


@router.get("/scheduling/upcoming", response_model=list[EquipmentResponse])
async def get_upcoming_calibrations(
    days: int = Query(default=30, le=365),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List equipment with calibrations due within a given window.

    Args:
        days: Number of days to look ahead. Defaults to 30.
        db: Database session.
        current_user: Authenticated user.

    Returns:
        List of equipment due for calibration within the window.
    """
    service = EquipmentService(db)
    return await service.get_upcoming_calibrations(days=days)


@router.post("/scheduling/scan")
async def scan_calibration_status(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Scan all equipment and update calibration statuses.

    Automatically transitions equipment to CALIBRATION_DUE or
    CALIBRATION_OVERDUE based on their next_calibration_due dates.

    Args:
        db: Database session.
        current_user: Authenticated user.

    Returns:
        Count of equipment records whose status was updated.
    """
    service = EquipmentService(db)
    changed = await service.update_calibration_status(
        str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
    )
    return {"updated_count": changed}


@router.get("/{equipment_id}", response_model=EquipmentResponse)
async def get_equipment(
    equipment_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve a single equipment record by its ID.

    Args:
        equipment_id: UUID of the equipment.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        The matching EquipmentResponse.

    Raises:
        HTTPException: 404 if the equipment does not exist or is deleted.
    """
    result = await db.execute(select(Equipment).where(Equipment.id == equipment_id, Equipment.is_deleted == False))
    eq = result.scalar_one_or_none()
    if not eq:
        raise HTTPException(status_code=404, detail="Equipment not found")
    return eq

@router.post("/{equipment_id}/calibrations", response_model=CalibrationResponse, status_code=201)
async def record_calibration(
    equipment_id: uuid.UUID,
    cal_in: CalibrationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Record a calibration event for a piece of equipment.

    Updates the equipment's calibration dates and status based on the
    calibration result (pass sets ACTIVE, fail sets QUARANTINED).

    Args:
        equipment_id: UUID of the equipment to calibrate.
        cal_in: Calibration record payload.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        The newly created CalibrationResponse.

    Raises:
        HTTPException: 404 if the equipment does not exist.
    """
    result = await db.execute(select(Equipment).where(Equipment.id == equipment_id))
    eq = result.scalar_one_or_none()
    if not eq:
        raise HTTPException(status_code=404, detail="Equipment not found")
    
    cal = Calibration(equipment_id=equipment_id, **cal_in.model_dump())
    db.add(cal)
    
    # Update equipment dates
    eq.last_calibration_date = cal_in.calibration_date
    eq.next_calibration_due = cal_in.next_due_date
    if cal_in.result == "fail":
        eq.status = EquipmentStatus.QUARANTINED
    else:
        eq.status = EquipmentStatus.ACTIVE
    
    await db.flush()
    
    audit = AuditService(db)
    await audit.log_event(
        "equipment_calibrated", str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
        "equipment", str(equipment_id), "calibrate",
        new_value=cal_in.model_dump_json(),
    )
    return cal

@router.get("/{equipment_id}/calibrations", response_model=list[CalibrationResponse])
async def list_calibrations(
    equipment_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List calibration records for a piece of equipment.

    Args:
        equipment_id: UUID of the equipment.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of CalibrationResponse objects ordered by date descending.
    """
    result = await db.execute(
        select(Calibration).where(Calibration.equipment_id == equipment_id)
        .order_by(Calibration.calibration_date.desc())
    )
    return list(result.scalars().all())

@router.post("/{equipment_id}/checks", response_model=EquipmentCheckResponse, status_code=201)
async def record_equipment_check(
    equipment_id: uuid.UUID,
    check_in: EquipmentCheckCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Record a routine check for a piece of equipment.

    A failed check quarantines the equipment.

    Args:
        equipment_id: UUID of the equipment to check.
        check_in: Equipment check payload.
        db: Async database session.
        current_user: The authenticated user performing the check.

    Returns:
        The newly created EquipmentCheckResponse.

    Raises:
        HTTPException: 404 if the equipment does not exist.
    """
    result = await db.execute(select(Equipment).where(Equipment.id == equipment_id))
    eq = result.scalar_one_or_none()
    if not eq:
        raise HTTPException(status_code=404, detail="Equipment not found")
    
    check = EquipmentCheck(
        equipment_id=equipment_id,
        performed_by_id=current_user.id,
        **check_in.model_dump(),
    )
    db.add(check)
    
    eq.last_check_date = check_in.check_date
    if check_in.result == "fail":
        eq.status = EquipmentStatus.QUARANTINED
    
    await db.flush()
    
    audit = AuditService(db)
    event_type = "equipment_check_fail" if check_in.result == "fail" else "equipment_checked"
    await audit.log_event(
        event_type, str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
        "equipment", str(equipment_id), "check",
        new_value=check_in.model_dump_json(),
    )
    return check

@router.get("/{equipment_id}/checks", response_model=list[EquipmentCheckResponse])
async def list_equipment_checks(
    equipment_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List routine check records for a piece of equipment.

    Args:
        equipment_id: UUID of the equipment.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of EquipmentCheckResponse objects ordered by date descending.
    """
    result = await db.execute(
        select(EquipmentCheck).where(EquipmentCheck.equipment_id == equipment_id)
        .order_by(EquipmentCheck.check_date.desc())
    )
    return list(result.scalars().all())


@router.post("/{equipment_id}/quarantine", response_model=EquipmentResponse)
async def quarantine_equipment(
    equipment_id: uuid.UUID,
    reason: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Quarantine a piece of equipment.

    Args:
        equipment_id: UUID of the equipment.
        reason: Reason for quarantine.
        db: Database session.
        current_user: Authenticated user.

    Returns:
        The quarantined equipment record.

    Raises:
        HTTPException: 404 if equipment not found.
    """
    service = EquipmentService(db)
    try:
        eq = await service.quarantine_equipment(
            equipment_id, reason,
            str(current_user.id),
            current_user.roles[0].name if current_user.roles else "user",
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return eq
