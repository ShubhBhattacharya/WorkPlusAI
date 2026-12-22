"""AI analysis, task recommendations, and human approval ORM models."""

from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from sqlalchemy import Date, DateTime, ForeignKey, Index, String, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import (
    AnalysisScope,
    AnalysisStatus,
    AnalysisTriggerType,
    ApprovalDecision,
    ApprovalMode,
    ConfidenceLevel,
    RecommendationStatus,
    TaskPriority,
)
from app.database.base import (
    Base,
    JSONType,
    TenantOwnedMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    enum_column_type,
)


class AiAnalysis(UUIDPrimaryKeyMixin, TenantOwnedMixin, TimestampMixin, Base):
    """Stores individual, team, or project AI analysis output with evidence references."""

    __tablename__ = "ai_analyses"
    __table_args__ = (
        UniqueConstraint("organization_id", "id", name="org_id"),
        Index("ix_ai_analyses_org_scope_status", "organization_id", "scope", "status"),
    )

    scope: Mapped[AnalysisScope] = mapped_column(
        enum_column_type(AnalysisScope, constraint_name="scope"),
        nullable=False,
    )
    trigger_type: Mapped[AnalysisTriggerType] = mapped_column(
        enum_column_type(AnalysisTriggerType, constraint_name="trigger_type"),
        nullable=False,
        default=AnalysisTriggerType.MANUAL,
    )
    status: Mapped[AnalysisStatus] = mapped_column(
        enum_column_type(AnalysisStatus, constraint_name="status"),
        nullable=False,
        default=AnalysisStatus.PENDING,
    )
    subject_user_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    department_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    project_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    requested_by_user_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    analysis_date: Mapped[date] = mapped_column(Date, nullable=False)
    analysis_version: Mapped[str] = mapped_column(String(40), nullable=False, default="v1")
    provider_name: Mapped[str | None] = mapped_column(String(80), nullable=True)
    model_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    structured_output: Mapped[dict[str, object] | None] = mapped_column(JSONType, nullable=True)
    evidence_refs: Mapped[list[dict[str, object]]] = mapped_column(
        JSONType, default=list, nullable=False
    )
    confidence: Mapped[ConfidenceLevel | None] = mapped_column(
        enum_column_type(ConfidenceLevel, constraint_name="confidence"),
        nullable=True,
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    recommendations: Mapped[list[Recommendation]] = relationship(
        back_populates="analysis",
        cascade="all, delete-orphan",
    )


class Recommendation(UUIDPrimaryKeyMixin, TenantOwnedMixin, TimestampMixin, Base):
    """Explainable AI-suggested next task requiring human review before assignment."""

    __tablename__ = "recommendations"
    __table_args__ = (
        UniqueConstraint("organization_id", "id", name="org_id"),
        Index("ix_recommendations_org_status", "organization_id", "status"),
    )

    analysis_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ai_analyses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    project_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    suggested_assignee_user_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(250), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    reasoning: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_refs: Mapped[list[dict[str, object]]] = mapped_column(
        JSONType, default=list, nullable=False
    )
    suggested_priority: Mapped[TaskPriority] = mapped_column(
        enum_column_type(TaskPriority, constraint_name="suggested_priority"),
        nullable=False,
        default=TaskPriority.MEDIUM,
    )
    confidence: Mapped[ConfidenceLevel | None] = mapped_column(
        enum_column_type(ConfidenceLevel, constraint_name="confidence"),
        nullable=True,
    )
    status: Mapped[RecommendationStatus] = mapped_column(
        enum_column_type(RecommendationStatus, constraint_name="status"),
        nullable=False,
        default=RecommendationStatus.SUGGESTED,
    )

    analysis: Mapped[AiAnalysis] = relationship(back_populates="recommendations")
    approvals: Mapped[list[Approval]] = relationship(
        back_populates="recommendation",
        cascade="all, delete-orphan",
    )


class Approval(UUIDPrimaryKeyMixin, TenantOwnedMixin, TimestampMixin, Base):
    """Auditable human approval or rejection record for an AI recommendation."""

    __tablename__ = "approvals"
    __table_args__ = (
        Index("ix_approvals_org_recommendation", "organization_id", "recommendation_id"),
    )

    recommendation_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("recommendations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    reviewer_user_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    decision: Mapped[ApprovalDecision] = mapped_column(
        enum_column_type(ApprovalDecision, constraint_name="decision"),
        nullable=False,
    )
    approval_mode: Mapped[ApprovalMode] = mapped_column(
        enum_column_type(ApprovalMode, constraint_name="approval_mode"),
        nullable=False,
        default=ApprovalMode.INDIVIDUAL,
    )
    bulk_batch_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        nullable=True,
        index=True,
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    decided_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    recommendation: Mapped[Recommendation] = relationship(back_populates="approvals")
