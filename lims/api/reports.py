"""Report management API routes.

Provides endpoints for creating, listing, approving, releasing, and
amending laboratory reports, as well as adding conformity statements.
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
from lims.models.report import Report, ReportStatus, ReportVersion, ConformityStatement
from lims.schemas.report import (
    ReportCreate, ReportResponse, ReportApprove, ReportAmend,
    ConformityStatementCreate,
)
from lims.services.audit_service import AuditService
from lims.services.report_service import ReportService

router = APIRouter()

@router.post("/", response_model=ReportResponse, status_code=201)
async def create_report(
    report_in: ReportCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new laboratory report.

    Optionally creates an initial version snapshot if content is provided.

    Args:
        report_in: Report creation payload.
        db: Async database session.
        current_user: The authenticated user preparing the report.

    Returns:
        The newly created ReportResponse.
    """
    report = Report(prepared_by_id=current_user.id, **report_in.model_dump())
    db.add(report)
    await db.flush()
    
    # Create initial version snapshot
    if report_in.content_markdown:
        version = ReportVersion(
            report_id=report.id, version_number=1,
            content_snapshot=report_in.content_markdown,
            created_by_id=current_user.id,
        )
        db.add(version)
    
    audit = AuditService(db)
    await audit.log_event(
        "report_generated", str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
        "report", str(report.id), "create",
        new_value=report_in.model_dump_json(),
    )
    return report

@router.get("/", response_model=list[ReportResponse])
async def list_reports(
    status: str | None = None,
    report_type: str | None = None,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List reports with optional status and type filtering.

    Args:
        status: Optional report status to filter by.
        report_type: Optional report type to filter by.
        limit: Maximum number of results (default 50, max 200).
        offset: Number of results to skip.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A list of ReportResponse objects.
    """
    stmt = select(Report).where(Report.is_deleted == False)
    if status:
        stmt = stmt.where(Report.status == status)
    if report_type:
        stmt = stmt.where(Report.report_type == report_type)
    stmt = stmt.order_by(Report.created_at.desc()).limit(limit).offset(offset)
    result = await db.execute(stmt)
    return list(result.scalars().all())

@router.get("/{report_id}", response_model=ReportResponse)
async def get_report(
    report_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve a single report by its ID.

    Args:
        report_id: UUID of the report.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        The matching ReportResponse.

    Raises:
        HTTPException: 404 if the report does not exist or is deleted.
    """
    result = await db.execute(select(Report).where(Report.id == report_id, Report.is_deleted == False))
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report

@router.post("/{report_id}/generate", response_model=ReportResponse)
async def generate_report_content(
    report_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate markdown report content from template.

    Renders the appropriate template with data from the associated
    sample and test results, saving the content to the report.

    Args:
        report_id: UUID of the report.
        db: Database session.
        current_user: Authenticated user.

    Returns:
        The updated report with generated markdown content.

    Raises:
        HTTPException: 404 if report not found, 400 if generation fails.
    """
    service = ReportService(db)
    try:
        report = await service.generate_report(report_id, str(current_user.id),
            current_user.roles[0].name if current_user.roles else "user")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except FileNotFoundError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return report

@router.get("/{report_id}/versions")
async def get_report_versions(
    report_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get the full version history of a report.

    Args:
        report_id: UUID of the report.
        db: Database session.
        current_user: Authenticated user.

    Returns:
        List of version snapshots with version numbers and change reasons.
    """
    service = ReportService(db)
    versions = await service.get_report_history(report_id)
    return [
        {
            "id": str(v.id),
            "version_number": v.version_number,
            "change_reason": v.change_reason,
            "created_by_id": str(v.created_by_id),
            "created_at": v.created_at.isoformat() if v.created_at else None,
        }
        for v in versions
    ]

@router.post("/{report_id}/approve", response_model=ReportResponse)
async def approve_report(
    report_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Approve a report, transitioning it to FINAL status.

    Only authorised signatories may approve reports. The report must be
    in DRAFT or PRELIMINARY status.

    Args:
        report_id: UUID of the report to approve.
        db: Async database session.
        current_user: The authenticated authorised signatory.

    Returns:
        The updated ReportResponse with FINAL status.

    Raises:
        HTTPException: 403 if the user is not an authorised signatory.
        HTTPException: 404 if the report does not exist.
        HTTPException: 400 if the report is not in an approvable status.
    """
    if not current_user.is_authorised_signatory:
        raise HTTPException(status_code=403, detail="Only authorised signatories can approve reports")
    
    result = await db.execute(select(Report).where(Report.id == report_id))
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    if report.status not in (ReportStatus.DRAFT, ReportStatus.PRELIMINARY):
        raise HTTPException(status_code=400, detail=f"Cannot approve report in status {report.status.value}")
    
    report.status = ReportStatus.FINAL
    report.approved_by_id = current_user.id
    report.approved_at = datetime.now(timezone.utc)
    
    audit = AuditService(db)
    await audit.log_event(
        "report_approved", str(current_user.id),
        "authorised_signatory", "report", str(report_id), "approve",
    )
    return report

@router.post("/{report_id}/release", response_model=ReportResponse)
async def release_report(
    report_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Release an approved report for distribution.

    The report must be in FINAL status before it can be released.

    Args:
        report_id: UUID of the report to release.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        The updated ReportResponse with a released_at timestamp.

    Raises:
        HTTPException: 404 if the report does not exist.
        HTTPException: 400 if the report has not been approved yet.
    """
    result = await db.execute(select(Report).where(Report.id == report_id))
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    if report.status != ReportStatus.FINAL:
        raise HTTPException(status_code=400, detail="Report must be approved before release")
    
    report.released_at = datetime.now(timezone.utc)
    
    audit = AuditService(db)
    await audit.log_event(
        "report_released", str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
        "report", str(report_id), "release",
    )
    return report

@router.post("/{report_id}/amend", response_model=ReportResponse)
async def amend_report(
    report_id: uuid.UUID,
    amend_in: ReportAmend,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Amend an existing report with new content.

    Creates a new version snapshot preserving the original content and
    sets the report status to AMENDED.

    Args:
        report_id: UUID of the report to amend.
        amend_in: Amendment payload with new content and change reason.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        The updated ReportResponse with AMENDED status.

    Raises:
        HTTPException: 404 if the report does not exist.
    """
    result = await db.execute(select(Report).where(Report.id == report_id))
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    previous_content = report.content_markdown
    report.content_markdown = amend_in.content_markdown
    report.status = ReportStatus.AMENDED
    
    # Create new version (preserves original per JTBD-09-02)
    max_ver = max((v.version_number for v in report.versions), default=0)
    version = ReportVersion(
        report_id=report.id, version_number=max_ver + 1,
        content_snapshot=amend_in.content_markdown,
        change_reason=amend_in.change_reason,
        created_by_id=current_user.id,
    )
    db.add(version)
    
    audit = AuditService(db)
    await audit.log_event(
        "result_amended", str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
        "report", str(report_id), "update",
        previous_value=previous_content,
        new_value=amend_in.content_markdown,
        reason=amend_in.change_reason,
    )
    return report

@router.post("/{report_id}/conformity", status_code=201)
async def add_conformity_statement(
    report_id: uuid.UUID,
    stmt_in: ConformityStatementCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add a conformity statement to a report.

    Regulatory conformity statements are not permitted per §7.8.6.1.

    Args:
        report_id: UUID of the parent report.
        stmt_in: Conformity statement payload.
        db: Async database session.
        current_user: The authenticated user.

    Returns:
        A dict with the statement ID and conformity result.

    Raises:
        HTTPException: 400 if the statement is for regulatory compliance.
    """
    # Per JTBD-12-06: Cannot make conformity statements for regulatory compliance
    if stmt_in.is_regulatory:
        raise HTTPException(status_code=400, detail="Conformity statements cannot be made for regulatory compliance purposes per §7.8.6.1")
    
    cs = ConformityStatement(report_id=report_id, **stmt_in.model_dump())
    db.add(cs)
    await db.flush()
    
    audit = AuditService(db)
    await audit.log_event(
        "conformity_assessed", str(current_user.id),
        current_user.roles[0].name if current_user.roles else "user",
        "report", str(report_id), "create",
        new_value=stmt_in.model_dump_json(),
    )
    return {"id": str(cs.id), "conformity_result": cs.conformity_result}
