"""Generic repository primitives with mandatory tenant scoping."""

from __future__ import annotations

from typing import Any, Generic, TypeVar
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ResourceNotFoundError, TenantAccessError, TenantContextError
from app.core.tenant import TenantContext
from app.database.base import Base
from app.database.session import apply_tenant_context

ModelT = TypeVar("ModelT", bound=Base)


class TenantScopedRepository(Generic[ModelT]):
    """Base repository requiring an explicit TenantContext for every operation.

    This prevents accidental unrestricted queries against tenant-owned tables.
    """

    model: type[ModelT]

    def __init__(self, session: Session, context: TenantContext) -> None:
        if not isinstance(context, TenantContext):
            raise TenantContextError("A valid TenantContext is required.")
        self.session = session
        self.context = context
        apply_tenant_context(session, context)

    @property
    def _org_column(self) -> Any:
        return getattr(self.model, "organization_id")

    @property
    def _id_column(self) -> Any:
        return getattr(self.model, "id")

    def get_by_id(self, record_id: UUID) -> ModelT | None:
        """Return a record strictly within the active organization scope."""
        stmt = select(self.model).where(
            self._id_column == record_id,
            self._org_column == self.context.organization_id,
        )
        return self.session.execute(stmt).scalar_one_or_none()

    def require_by_id(self, record_id: UUID) -> ModelT:
        """Return a tenant-scoped record or raise ResourceNotFoundError."""
        record = self.get_by_id(record_id)
        if record is None:
            raise ResourceNotFoundError(
                f"{self.model.__name__} {record_id} was not found in this organization."
            )
        return record

    def list_all(self, *, limit: int = 100, offset: int = 0) -> list[ModelT]:
        """List records belonging strictly to the active organization."""
        stmt = (
            select(self.model)
            .where(self._org_column == self.context.organization_id)
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.execute(stmt).scalars().all())

    def create(self, **kwargs: Any) -> ModelT:
        """Create a tenant-owned record pinned to the active organization."""
        provided_org = kwargs.pop("organization_id", None)
        if provided_org is not None and provided_org != self.context.organization_id:
            raise TenantAccessError(
                "Cross-organization write rejected: organization_id does not match TenantContext."
            )
        instance = self.model(organization_id=self.context.organization_id, **kwargs)
        self.session.add(instance)
        self.session.flush()
        return instance

    def delete(self, record: ModelT) -> None:
        """Delete a tenant-owned record after verifying organization ownership."""
        record_org_id = getattr(record, "organization_id", None)
        if record_org_id != self.context.organization_id:
            raise TenantAccessError(
                "Cross-organization delete rejected: record belongs to a different organization."
            )
        self.session.delete(record)
        self.session.flush()
