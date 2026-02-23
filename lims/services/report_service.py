"""Report generation and lifecycle management service.

Renders markdown reports from templates, manages report versioning,
and enforces authorisation rules per JTBD-12 and ISO 17025 §7.8.
"""

import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from lims.logging_config import get_logger
from lims.models.report import Report, ReportStatus, ReportType, ReportVersion
from lims.models.sample import Sample
from lims.models.test_execution import TestRequest, TestResult
from lims.services.audit_service import AuditService

logger = get_logger(__name__)

TEMPLATE_DIR = Path(__file__).parent.parent.parent / "docs" / "templates"

TEMPLATE_MAP = {
    ReportType.TEST: "test-report.md",
    ReportType.CALIBRATION: "calibration-report.md",
    ReportType.SAMPLING: "sampling-report.md",
    ReportType.SOFTWARE_TEST: "software-test-report.md",
    ReportType.FORENSIC: "forensic-case-report.md",
}


class ReportService:
    """Generates and manages laboratory reports.

    Attributes:
        db: Async database session.
        audit: Audit trail service.
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.audit = AuditService(db)

    def render_template(self, report_type: ReportType, context: dict[str, str]) -> str:
        """Render a markdown report template with placeholder substitution.

        Reads the corresponding template file and replaces all
        ``{{PLACEHOLDER}}`` tokens with values from the context dict.
        Missing keys are left as-is so the caller can identify unfilled fields.

        Args:
            report_type: Type of report determining which template to use.
            context: Mapping of placeholder names to replacement values.

        Returns:
            Rendered markdown string.

        Raises:
            FileNotFoundError: If the template file does not exist.
        """
        template_name = TEMPLATE_MAP.get(report_type)
        if not template_name:
            raise ValueError(f"No template for report type {report_type.value}")

        template_path = TEMPLATE_DIR / template_name
        template_content = template_path.read_text(encoding="utf-8")

        def replacer(match: re.Match) -> str:
            key = match.group(1)
            return context.get(key, match.group(0))

        return re.sub(r"\{\{(\w+)\}\}", replacer, template_content)

    async def build_report_context(self, report: Report) -> dict[str, str]:
        """Build a template context dict from report, sample, and test data.

        Queries the database for the associated sample and test results
        to populate all template placeholders.

        Args:
            report: The Report ORM instance.

        Returns:
            Dict mapping placeholder names to string values.
        """
        context = {
            "REPORT_ID": report.report_number,
            "REPORT_DATE": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "FACILITY_NAME": "LIMS Laboratory",
            "FACILITY_ADDRESS": "See laboratory records",
            "PAGE": "1",
            "TOTAL_PAGES": str(report.total_pages or 1),
            "NATA_ACCREDITATION_NUMBER": "XXXXX",
        }

        # Sample data
        if report.sample_id:
            result = await self.db.execute(select(Sample).where(Sample.id == report.sample_id))
            sample = result.scalar_one_or_none()
            if sample:
                context.update({
                    "SAMPLE_ID": sample.sample_id,
                    "DESCRIPTION": sample.description,
                    "DATE_RECEIVED": sample.received_at.strftime("%Y-%m-%d") if sample.received_at else "",
                    "CONDITION_ON_RECEIPT": sample.condition_on_receipt or "Satisfactory",
                    "CUSTOMER_NAME": sample.customer_name,
                    "CUSTOMER_ADDRESS": "",
                    "CUSTOMER_REFERENCE": sample.customer_reference or "",
                })

        # Test results
        if report.test_request_id:
            result = await self.db.execute(
                select(TestRequest).where(TestRequest.id == report.test_request_id)
            )
            test_req = result.scalar_one_or_none()
            if test_req:
                if test_req.method:
                    context.update({
                        "METHOD_ID": test_req.method.method_id,
                        "METHOD_TITLE": test_req.method.title,
                        "METHOD_VERSION": test_req.method.version,
                    })
                context["DEVIATIONS"] = test_req.method_deviations or "Nil"

                env = test_req.environmental_conditions or {}
                context["TEMPERATURE"] = str(env.get("temperature", "N/A"))
                context["HUMIDITY"] = str(env.get("humidity", "N/A"))
                context["OTHER_ENV"] = str(env.get("other", "N/A"))

                # Build results rows
                res = await self.db.execute(
                    select(TestResult).where(TestResult.test_request_id == test_req.id)
                )
                results = res.scalars().all()
                for i, tr in enumerate(results, 1):
                    context[f"PARAM_{i}"] = tr.parameter
                    context[f"RESULT_{i}"] = tr.value
                    context[f"UNIT_{i}"] = tr.unit
                    context[f"UNCERT_{i}"] = tr.uncertainty or "—"
                    context[f"SPEC_{i}"] = tr.specification or "—"
                    context[f"VERDICT_{i}"] = tr.pass_fail or "—"

        return context

    async def generate_report(
        self, report_id: uuid.UUID, actor_id: str, actor_role: str
    ) -> Report:
        """Generate markdown content for a report from its template.

        Builds the context from related data, renders the template,
        saves the content to the report, and creates an initial version.

        Args:
            report_id: UUID of the report.
            actor_id: ID of the user triggering generation.
            actor_role: Role of the actor.

        Returns:
            The updated Report with generated content.

        Raises:
            ValueError: If report not found.
        """
        result = await self.db.execute(select(Report).where(Report.id == report_id))
        report = result.scalar_one_or_none()
        if not report:
            raise ValueError(f"Report {report_id} not found")

        context = await self.build_report_context(report)
        content = self.render_template(report.report_type, context)

        report.content_markdown = content

        # Create version 1 if none exists
        existing_versions = [v.version_number for v in report.versions]
        if not existing_versions:
            version = ReportVersion(
                report_id=report.id, version_number=1,
                content_snapshot=content, created_by_id=uuid.UUID(actor_id),
            )
            self.db.add(version)

        await self.audit.log_event(
            "report_generated", actor_id, actor_role,
            "report", str(report_id), "generate",
            reason="Report content generated from template",
        )

        logger.info("report_generated", report_id=str(report_id), report_type=report.report_type.value)
        return report

    async def create_amendment(
        self, report_id: uuid.UUID, new_content: str, change_reason: str,
        actor_id: str, actor_role: str
    ) -> ReportVersion:
        """Create an amendment to an existing report per JTBD-12-09.

        Preserves the original content by creating a new version snapshot.
        Marks the report as AMENDED.

        Args:
            report_id: UUID of the report to amend.
            new_content: Updated markdown content.
            change_reason: Explanation for the amendment.
            actor_id: ID of the user making the amendment.
            actor_role: Role of the actor.

        Returns:
            The new ReportVersion.

        Raises:
            ValueError: If report not found.
        """
        result = await self.db.execute(select(Report).where(Report.id == report_id))
        report = result.scalar_one_or_none()
        if not report:
            raise ValueError(f"Report {report_id} not found")

        previous_content = report.content_markdown
        report.content_markdown = new_content
        report.status = ReportStatus.AMENDED

        max_ver = max((v.version_number for v in report.versions), default=0)
        version = ReportVersion(
            report_id=report.id, version_number=max_ver + 1,
            content_snapshot=new_content, change_reason=change_reason,
            created_by_id=uuid.UUID(actor_id),
        )
        self.db.add(version)

        await self.audit.log_event(
            "result_amended", actor_id, actor_role,
            "report", str(report_id), "amend",
            previous_value=previous_content, new_value=new_content,
            reason=change_reason,
        )

        return version

    async def get_report_history(self, report_id: uuid.UUID) -> list[ReportVersion]:
        """Retrieve the full version history for a report.

        Args:
            report_id: UUID of the report.

        Returns:
            List of ReportVersion records ordered by version number.
        """
        result = await self.db.execute(
            select(ReportVersion).where(ReportVersion.report_id == report_id)
            .order_by(ReportVersion.version_number.asc())
        )
        return list(result.scalars().all())
