"""Repositories for organizations, users, and memberships."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import TenantAccessError
from app.core.tenant import TenantContext
from app.database.session import apply_tenant_context
from app.models.organization import Membership, Organization, User
from app.repositories.base import TenantScopedRepository


class OrganizationRepository:
    """Repository for the tenant-root `organizations` table."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, **kwargs: object) -> Organization:
        org = Organization(**kwargs)
        self.session.add(org)
        self.session.flush()
        return org

    def get_scoped(self, context: TenantContext) -> Organization | None:
        """Return only the organization matching the active TenantContext."""
        apply_tenant_context(self.session, context)
        stmt = select(Organization).where(Organization.id == context.organization_id)
        return self.session.execute(stmt).scalar_one_or_none()

    def get_by_slug_scoped(self, slug: str, context: TenantContext) -> Organization | None:
        """Look up an organization by slug strictly within the active TenantContext."""
        apply_tenant_context(self.session, context)
        stmt = select(Organization).where(
            Organization.slug == slug,
            Organization.id == context.organization_id,
        )
        return self.session.execute(stmt).scalar_one_or_none()

    def assert_matches_context(self, organization_id: UUID, context: TenantContext) -> None:
        if organization_id != context.organization_id:
            raise TenantAccessError("Cross-organization access to organization record rejected.")


class UserRepository:
    """Global identity repository (users join organizations via memberships).

    Organization-scoped lookups must always join through `Membership`.
    """

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, **kwargs: object) -> User:
        """Owner/bootstrap-only user creation until Phase 2B definer functions exist."""
        user = User(**kwargs)
        self.session.add(user)
        self.session.flush()
        return user

    def get_by_id_in_tenant(self, user_id: UUID, context: TenantContext) -> User | None:
        """Return a user only if they hold a membership in the active organization."""
        apply_tenant_context(self.session, context)
        stmt = (
            select(User)
            .join(Membership, Membership.user_id == User.id)
            .where(
                User.id == user_id,
                Membership.organization_id == context.organization_id,
            )
        )
        return self.session.execute(stmt).scalar_one_or_none()

    def list_by_tenant(self, context: TenantContext, *, limit: int = 100) -> list[User]:
        """List users belonging to the active organization via membership."""
        apply_tenant_context(self.session, context)
        stmt = (
            select(User)
            .join(Membership, Membership.user_id == User.id)
            .where(Membership.organization_id == context.organization_id)
            .limit(limit)
        )
        return list(self.session.execute(stmt).scalars().all())


class MembershipRepository(TenantScopedRepository[Membership]):
    model = Membership

    def get_by_user(self, user_id: UUID) -> Membership | None:
        stmt = select(Membership).where(
            Membership.organization_id == self.context.organization_id,
            Membership.user_id == user_id,
        )
        return self.session.execute(stmt).scalar_one_or_none()
