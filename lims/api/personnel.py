"""Personnel management API routes.

Provides endpoints for managing laboratory personnel records, including
qualifications, training records, and competence assessments.
"""

import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from lims.database import get_db
from lims.api.auth import get_current_user
from lims.models.auth import User
from lims.models.personnel import Personnel, Qualification, TrainingRecord, CompetenceAssessment
from lims.schemas.personnel import (
    PersonnelCreate, PersonnelResponse,
    QualificationCreate, QualificationResponse,
    TrainingRecordCreate, CompetenceAssessmentCreate,
)
from lims.services.audit_service import AuditService

router = APIRouter()

@router.post("/", response_model=PersonnelResponse, status_code=201)
async def create_personnel(
    p_in: PersonnelCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new personnel record.

    Args:
        p_in: Personnel creation payload.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        The newly created PersonnelResponse.
    """
    personnel = Personnel(**p_in.model_dump())
    db.add(personnel)
    await db.flush()
    
    audit = AuditService(db)
    await audit.log_event(
        "personnel_authorised", str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
        "personnel", str(personnel.id), "create",
        new_value=p_in.model_dump_json(),
    )
    return personnel

@router.get("/", response_model=list[PersonnelResponse])
async def list_personnel(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all active personnel records.

    Args:
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of PersonnelResponse objects.
    """
    result = await db.execute(select(Personnel).where(Personnel.is_deleted == False))
    return list(result.scalars().all())

@router.get("/{personnel_id}", response_model=PersonnelResponse)
async def get_personnel(
    personnel_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve a single personnel record by its ID.

    Args:
        personnel_id: UUID of the personnel record.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        The matching PersonnelResponse.

    Raises:
        HTTPException: 404 if the personnel record is not found.
    """
    result = await db.execute(select(Personnel).where(Personnel.id == personnel_id))
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(status_code=404, detail="Personnel record not found")
    return p

@router.post("/{personnel_id}/qualifications", response_model=QualificationResponse, status_code=201)
async def add_qualification(
    personnel_id: uuid.UUID,
    q_in: QualificationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add a qualification to a personnel record.

    Args:
        personnel_id: UUID of the personnel record.
        q_in: Qualification creation payload.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        The newly created QualificationResponse.
    """
    qual = Qualification(personnel_id=personnel_id, **q_in.model_dump())
    db.add(qual)
    await db.flush()
    
    audit = AuditService(db)
    await audit.log_event(
        "personnel_authorised", str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
        "personnel", str(personnel_id), "update",
        new_value=q_in.model_dump_json(),
        reason="Qualification added",
    )
    return qual

@router.post("/{personnel_id}/training", status_code=201)
async def add_training(
    personnel_id: uuid.UUID,
    t_in: TrainingRecordCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add a training record to a personnel record.

    Args:
        personnel_id: UUID of the personnel record.
        t_in: Training record creation payload.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A dict with the training record ID.
    """
    training = TrainingRecord(personnel_id=personnel_id, **t_in.model_dump())
    db.add(training)
    await db.flush()
    return {"id": str(training.id)}

@router.post("/{personnel_id}/competence", status_code=201)
async def add_competence_assessment(
    personnel_id: uuid.UUID,
    c_in: CompetenceAssessmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add a competence assessment to a personnel record.

    Args:
        personnel_id: UUID of the personnel record.
        c_in: Competence assessment creation payload.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A dict with the assessment ID and result.
    """
    assessment = CompetenceAssessment(personnel_id=personnel_id, **c_in.model_dump())
    db.add(assessment)
    await db.flush()
    return {"id": str(assessment.id), "result": assessment.result}
