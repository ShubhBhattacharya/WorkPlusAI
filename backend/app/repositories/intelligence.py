"""Tenant-scoped repositories for AI analyses, recommendations, and approvals."""

from __future__ import annotations

from app.models.intelligence import AiAnalysis, Approval, Recommendation
from app.repositories.base import TenantScopedRepository


class AiAnalysisRepository(TenantScopedRepository[AiAnalysis]):
    model = AiAnalysis


class RecommendationRepository(TenantScopedRepository[Recommendation]):
    model = Recommendation


class ApprovalRepository(TenantScopedRepository[Approval]):
    model = Approval
