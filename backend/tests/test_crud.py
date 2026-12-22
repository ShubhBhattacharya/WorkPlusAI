"""End-to-end CRUD tests covering all 16 SQLAlchemy models inside one tenant."""

from __future__ import annotations

from datetime import UTC, date, datetime

from sqlalchemy.orm import Session

from app.core.enums import (
    AnalysisScope,
    AnalysisStatus,
    AnalysisTriggerType,
    ApprovalDecision,
    ApprovalMode,
    ConfidenceLevel,
    FindingSeverity,
    IntegrationStatus,
    NotificationType,
    RecommendationStatus,
    ReportSourceType,
    ScanStatus,
    TaskPriority,
    TaskStatus,
)
from app.core.tenant import TenantContext
from app.models.organization import Organization, User
from app.repositories.intelligence import (
    AiAnalysisRepository,
    ApprovalRepository,
    RecommendationRepository,
)
from app.repositories.platform import (
    AuditLogRepository,
    IntegrationRepository,
    NotificationRepository,
    ScanFindingRepository,
    WebsiteScanRepository,
)
from app.repositories.work import (
    DailyReportRepository,
    DepartmentRepository,
    ProjectRepository,
    TaskRepository,
    TaskUpdateRepository,
)


def test_full_domain_crud_lifecycle(db_session: Session, two_tenants: dict[str, object]) -> None:
    org_a: Organization = two_tenants["org_a"]  # type: ignore[assignment]
    user_a: User = two_tenants["user_a"]  # type: ignore[assignment]
    ctx_a: TenantContext = two_tenants["ctx_a"]  # type: ignore[assignment]

    dept = DepartmentRepository(db_session, ctx_a).create(
        name="Platform Engineering",
        lead_user_id=user_a.id,
    )
    project = ProjectRepository(db_session, ctx_a).create(
        name="Core Backend",
        code="CORE",
        department_id=dept.id,
        manager_user_id=user_a.id,
    )
    report = DailyReportRepository(db_session, ctx_a).create(
        user_id=user_a.id,
        project_id=project.id,
        report_date=date(2026, 12, 22),
        source_type=ReportSourceType.FORM,
        completed_work="Created initial SQLAlchemy schema.",
        pending_work="Verify live PostgreSQL RLS in Phase 2B.",
        blockers="Docker daemon not running locally.",
        submitted_at=datetime.now(UTC),
    )
    analysis = AiAnalysisRepository(db_session, ctx_a).create(
        scope=AnalysisScope.PROJECT,
        trigger_type=AnalysisTriggerType.MANUAL,
        status=AnalysisStatus.COMPLETED,
        project_id=project.id,
        requested_by_user_id=user_a.id,
        analysis_date=date(2026, 12, 22),
        analysis_version="v1",
        summary="Schema foundation complete; live PostgreSQL test pending.",
        evidence_refs=[{"type": "daily_report", "id": str(report.id)}],
        confidence=ConfidenceLevel.HIGH,
        completed_at=datetime.now(UTC),
    )
    recommendation = RecommendationRepository(db_session, ctx_a).create(
        analysis_id=analysis.id,
        project_id=project.id,
        suggested_assignee_user_id=user_a.id,
        title="Run Alembic migration against local PostgreSQL",
        reasoning="Offline SQL verified; live DB test needed before Phase 2B auth.",
        evidence_refs=[{"type": "ai_analysis", "id": str(analysis.id)}],
        suggested_priority=TaskPriority.HIGH,
        confidence=ConfidenceLevel.HIGH,
        status=RecommendationStatus.SUGGESTED,
    )
    approval = ApprovalRepository(db_session, ctx_a).create(
        recommendation_id=recommendation.id,
        reviewer_user_id=user_a.id,
        decision=ApprovalDecision.APPROVED,
        approval_mode=ApprovalMode.INDIVIDUAL,
        notes="Approved for next sprint.",
        decided_at=datetime.now(UTC),
    )
    task = TaskRepository(db_session, ctx_a).create(
        project_id=project.id,
        assignee_user_id=user_a.id,
        created_by_user_id=user_a.id,
        title="Execute PostgreSQL migration check",
        status=TaskStatus.TODO,
        priority=TaskPriority.HIGH,
        source_recommendation_id=recommendation.id,
    )
    update = TaskUpdateRepository(db_session, ctx_a).create(
        task_id=task.id,
        author_user_id=user_a.id,
        previous_status=TaskStatus.TODO,
        new_status=TaskStatus.IN_PROGRESS,
        comment="Preparing local Docker environment.",
    )
    notification = NotificationRepository(db_session, ctx_a).create(
        recipient_user_id=user_a.id,
        notification_type=NotificationType.APPROVAL_DECISION,
        title="Recommendation approved",
        message="Your recommendation was approved.",
        resource_type="approval",
        resource_id=approval.id,
    )
    audit = AuditLogRepository(db_session, ctx_a).create(
        actor_user_id=user_a.id,
        action="recommendation.approved",
        resource_type="recommendation",
        resource_id=recommendation.id,
        details={"decision": approval.decision.value},
    )
    scan = WebsiteScanRepository(db_session, ctx_a).create(
        project_id=project.id,
        requested_by_user_id=user_a.id,
        target_url="https://example.com",
        authorization_confirmed=True,
        status=ScanStatus.COMPLETED,
    )
    finding = ScanFindingRepository(db_session, ctx_a).create(
        scan_id=scan.id,
        category="headers",
        severity=FindingSeverity.LOW,
        title="Missing sample header",
        description="Informational test finding.",
    )
    integration = IntegrationRepository(db_session, ctx_a).create(
        provider_key="local-ai-gateway",
        display_name="Local AI Gateway",
        category="ai",
        status=IntegrationStatus.INACTIVE,
        config={},
    )
    db_session.commit()

    # Verify all created records belong to org_a and can be retrieved scoped.
    for repo_cls, record_id in (
        (DepartmentRepository, dept.id),
        (ProjectRepository, project.id),
        (DailyReportRepository, report.id),
        (AiAnalysisRepository, analysis.id),
        (RecommendationRepository, recommendation.id),
        (ApprovalRepository, approval.id),
        (TaskRepository, task.id),
        (TaskUpdateRepository, update.id),
        (NotificationRepository, notification.id),
        (AuditLogRepository, audit.id),
        (WebsiteScanRepository, scan.id),
        (ScanFindingRepository, finding.id),
        (IntegrationRepository, integration.id),
    ):
        found = repo_cls(db_session, ctx_a).get_by_id(record_id)
        assert found is not None
        assert getattr(found, "organization_id") == org_a.id
