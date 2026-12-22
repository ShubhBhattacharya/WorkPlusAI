"""SQLAlchemy 2 declarative base, naming conventions, and reusable column mixins."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from enum import StrEnum

from sqlalchemy import DateTime, Enum, ForeignKey, JSON, MetaData, Uuid, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column


def enum_column_type(enum_cls: type[StrEnum], *, constraint_name: str) -> Enum:
    """Create a cross-dialect VARCHAR Enum storing lowercase `.value` strings.

    Prevents SQLAlchemy's default behavior of storing UPPERCASE member names,
    keeping ORM models aligned with Alembic CHECK constraints.
    """
    return Enum(
        enum_cls,
        native_enum=False,
        length=32,
        create_constraint=True,
        name=constraint_name,
        values_callable=lambda cls: [member.value for member in cls],
    )

# Deterministic constraint naming convention for Alembic migrations.
NAMING_CONVENTION: dict[str, str] = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

# Cross-dialect JSON type: native JSONB on PostgreSQL, standard JSON on SQLite tests.
JSONType = JSON().with_variant(JSONB(), "postgresql")


def utc_now() -> datetime:
    """Return timezone-aware UTC timestamp."""
    return datetime.now(UTC)


class Base(DeclarativeBase):
    """Base declarative class shared by all WorkPlus AI ORM models."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


class UUIDPrimaryKeyMixin:
    """Provides a UUID primary key column compatible with PostgreSQL and SQLite."""

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )


class TimestampMixin:
    """Provides timezone-aware created_at and updated_at audit columns."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        server_default=func.now(),
        nullable=False,
    )


class TenantOwnedMixin:
    """Marks a table as strictly owned by a single organization tenant.

    Every tenant-owned table includes an indexed non-null `organization_id` FK
    referencing `organizations.id` with CASCADE delete when an org is removed.
    """

    @declared_attr
    def organization_id(cls) -> Mapped[UUID]:
        return mapped_column(
            Uuid(as_uuid=True),
            ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        )
