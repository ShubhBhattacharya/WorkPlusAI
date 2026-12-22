"""Tenant-scoped daily reporting service enforcing organization ownership."""

from __future__ import annotations

from datetime import date

from uuid import UUID

from sqlalchemy.orm import Session

from app.core.enums import ReportSourceType, ReportStatus
from app.core.exceptions import TenantAccessError
from app.core.tenant import TenantContext
from app.models.work import DailyReport
from app.repositories.organization import MembershipRepository
from app.repositories.work import DailyReportRepository, ProjectRepository


class ReportingService:
    """Handles daily report creation scoped to a single organization tenant."""

    def __init__(self, session: Session, context: TenantContext) -> None:
        self.session = session
        self.context = context
        self.memberships = MembershipRepository(session, context)
        self.projects = ProjectRepository(session, context)
        self.reports = DailyReportRepository(session, context)

    def submit_report(
        self,
        *,
        user_id: UUID,
        report_date: date,
        completed_work: str,
        pending_work: str,
        blockers: str | None = None,
        project_id: UUID | None = None,
        source_type: ReportSourceType = ReportSourceType.FORM,
        status: ReportStatus = ReportStatus.SUBMITTED,
    ) -> DailyReport:
        membership = self.memberships.get_by_user(user_id)
        if membership is None:
            raise TenantAccessError(
                "Author does not hold a membership in this organization."
            )

        if project_id is not None:
            project = self.projects.get_by_id(project_id)
            if project is None:
                raise TenantAccessError(
                    "Referenced project does not exist in this organization."
                )

        return self.reports.create(
            user_id=user_id,
            project_id=project_id,
            report_date=report_date,
            source_type=source_type,
            status=status,
            completed_work=completed_work,
            pending_work=pending_work,
            blockers=blockers,
        )
