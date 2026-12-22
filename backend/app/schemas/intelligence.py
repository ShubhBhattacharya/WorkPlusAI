"""Pydantic v2 schemas for AI analyses, recommendations, and approvals."""

from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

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
from app.schemas.common import TimestampedSchema


class AiAnalysisRead(TimestampedSchema):
    organization_id: UUID
    scope: AnalysisScope
    trigger_type: AnalysisTriggerType
    status: AnalysisStatus
    analysis_date: date
    analysis_version: str
    summary: str | None
    confidence: ConfidenceLevel | None
    evidence_refs: list[dict[str, object]]
    completed_at: datetime | None


class RecommendationRead(TimestampedSchema):
    organization_id: UUID
    analysis_id: UUID
    project_id: UUID | None
    suggested_assignee_user_id: UUID | None
    title: str
    description: str | None
    reasoning: str
    evidence_refs: list[dict[str, object]]
    suggested_priority: TaskPriority
    confidence: ConfidenceLevel | None
    status: RecommendationStatus


class ApprovalCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    recommendation_id: UUID
    decision: ApprovalDecision
    approval_mode: ApprovalMode = ApprovalMode.INDIVIDUAL
    notes: str | None = Field(default=None, max_length=2000)
