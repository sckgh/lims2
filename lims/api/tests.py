"""Test execution API routes.

Provides endpoints for managing test methods, creating test requests,
and recording test results.
"""

import uuid
import json
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from lims.database import get_db
from lims.api.auth import get_current_user
from lims.models.auth import User
from lims.models.test_execution import TestRequest, TestRequestStatus, TestResult, MethodReference
from lims.schemas.test_execution import (
    TestRequestCreate, TestRequestResponse,
    TestResultCreate, TestResultResponse,
    MethodReferenceCreate, MethodReferenceResponse,
)
from lims.services.audit_service import AuditService

router = APIRouter()

# --- Methods ---
@router.post("/methods", response_model=MethodReferenceResponse, status_code=201)
async def create_method(
    method_in: MethodReferenceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new test method reference.

    Args:
        method_in: Method reference creation payload.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        The newly created MethodReferenceResponse.
    """
    method = MethodReference(**method_in.model_dump())
    db.add(method)
    await db.flush()
    
    audit = AuditService(db)
    await audit.log_event(
        "method_changed", str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
        "method", str(method.id), "create",
        new_value=method_in.model_dump_json(),
    )
    return method

@router.get("/methods", response_model=list[MethodReferenceResponse])
async def list_methods(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all active test method references.

    Args:
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of MethodReferenceResponse objects.
    """
    result = await db.execute(select(MethodReference).where(MethodReference.is_deleted == False))
    return list(result.scalars().all())

# --- Test Requests ---
@router.post("/requests", response_model=TestRequestResponse, status_code=201)
async def create_test_request(
    req_in: TestRequestCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new test request.

    Args:
        req_in: Test request creation payload.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        The newly created TestRequestResponse.
    """
    request = TestRequest(**req_in.model_dump())
    db.add(request)
    await db.flush()
    
    audit = AuditService(db)
    await audit.log_event(
        "test_started", str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
        "test_request", str(request.id), "create",
        new_value=req_in.model_dump_json(),
    )
    return request

@router.get("/requests", response_model=list[TestRequestResponse])
async def list_test_requests(
    status: str | None = None,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List test requests with optional status filtering and pagination.

    Args:
        status: Optional test request status to filter by.
        limit: Maximum number of results (default 50, max 200).
        offset: Number of results to skip.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of TestRequestResponse objects.
    """
    stmt = select(TestRequest).where(TestRequest.is_deleted == False)
    if status:
        stmt = stmt.where(TestRequest.status == status)
    stmt = stmt.order_by(TestRequest.created_at.desc()).limit(limit).offset(offset)
    result = await db.execute(stmt)
    return list(result.scalars().all())

# --- Test Results ---
@router.post("/requests/{request_id}/results", response_model=TestResultResponse, status_code=201)
async def record_result(
    request_id: uuid.UUID,
    result_in: TestResultCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Record a test result against a test request.

    Args:
        request_id: UUID of the parent test request.
        result_in: Test result payload.
        db: Async database session.
        current_user: The authenticated user recording the result.

    Returns:
        The newly created TestResultResponse.

    Raises:
        HTTPException: 404 if the test request does not exist.
    """
    # Verify test request exists
    req_result = await db.execute(select(TestRequest).where(TestRequest.id == request_id))
    tr = req_result.scalar_one_or_none()
    if not tr:
        raise HTTPException(status_code=404, detail="Test request not found")
    
    result = TestResult(
        test_request_id=request_id,
        recorded_by_id=current_user.id,
        **result_in.model_dump(),
    )
    db.add(result)
    await db.flush()
    
    audit = AuditService(db)
    await audit.log_event(
        "result_recorded", str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
        "test_result", str(result.id), "create",
        new_value=result_in.model_dump_json(),
    )
    return result

@router.get("/requests/{request_id}/results", response_model=list[TestResultResponse])
async def list_results(
    request_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all test results for a given test request.

    Args:
        request_id: UUID of the parent test request.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of TestResultResponse objects.
    """
    result = await db.execute(
        select(TestResult).where(TestResult.test_request_id == request_id)
    )
    return list(result.scalars().all())
