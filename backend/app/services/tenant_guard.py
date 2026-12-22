"""Organization ownership verification helpers for cross-entity operations."""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.core.exceptions import TenantAccessError
from app.core.tenant import TenantContext


class HasOrganizationId(Protocol):
    organization_id: UUID


def assert_belongs_to_tenant(record: HasOrganizationId, context: TenantContext, label: str = "record") -> None:
    """Raise TenantAccessError if `record.organization_id` differs from context."""
    if record.organization_id != context.organization_id:
        raise TenantAccessError(
            f"Cross-organization access rejected: {label} belongs to a different organization."
        )


def assert_same_tenant(
    first: HasOrganizationId,
    second: HasOrganizationId,
    context: TenantContext,
) -> None:
    """Ensure two related records share the same organization as the active context."""
    assert_belongs_to_tenant(first, context, label=type(first).__name__)
    assert_belongs_to_tenant(second, context, label=type(second).__name__)
