"""Explicit multi-tenant context passed into repositories and services.

Note: Phase 2A establishes the tenant context contract only.
Authentication and verified context derivation from signed sessions/tokens
will be implemented in Phase 2B.
"""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.core.enums import UserRole
from app.core.exceptions import TenantContextError


@dataclass(frozen=True, slots=True)
class TenantContext:
    """Immutable organization scope required for all tenant-owned data operations."""

    organization_id: UUID
    actor_user_id: UUID | None = None
    actor_role: UserRole | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.organization_id, UUID):
            raise TenantContextError("organization_id must be a valid UUID.")
        if self.actor_user_id is not None and not isinstance(self.actor_user_id, UUID):
            raise TenantContextError("actor_user_id must be a valid UUID when provided.")
