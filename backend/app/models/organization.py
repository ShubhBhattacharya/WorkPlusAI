"""Organization, user, and membership ORM models."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import Boolean, Enum, ForeignKey, Index, String, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import MembershipStatus, UserRole
from app.database.base import (
    Base,
    JSONType,
    TenantOwnedMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)


class Organization(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Tenant root representing a single isolated company workspace."""

    __tablename__ = "organizations"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    industry: Mapped[str | None] = mapped_column(String(100), nullable=True)
    size_band: Mapped[str | None] = mapped_column(String(50), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    settings: Mapped[dict[str, object]] = mapped_column(JSONType, default=dict, nullable=False)

    memberships: Mapped[list[Membership]] = relationship(
        back_populates="organization",
        cascade="all, delete-orphan",
    )
    departments: Mapped[list[Department]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        back_populates="organization",
        cascade="all, delete-orphan",
    )
    projects: Mapped[list[Project]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        back_populates="organization",
        cascade="all, delete-orphan",
    )


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Global user identity linked to organizations via memberships.

    Note: Authentication credentials, password reset tokens, and session state
    belong to Phase 2B. `password_hash` is nullable in Phase 2A so no fake
    auth logic is introduced prematurely.
    """

    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(320), nullable=False, unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    profile_metadata: Mapped[dict[str, object]] = mapped_column(
        JSONType, default=dict, nullable=False
    )

    memberships: Mapped[list[Membership]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )


class Membership(UUIDPrimaryKeyMixin, TenantOwnedMixin, TimestampMixin, Base):
    """Associates a User with an Organization and assigns an RBAC role."""

    __tablename__ = "memberships"
    __table_args__ = (
        UniqueConstraint("organization_id", "user_id", name="org_user"),
        Index("ix_memberships_org_role", "organization_id", "role"),
    )

    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    department_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, native_enum=False, length=32, create_constraint=True),
        nullable=False,
        default=UserRole.EMPLOYEE,
    )
    status: Mapped[MembershipStatus] = mapped_column(
        Enum(MembershipStatus, native_enum=False, length=32, create_constraint=True),
        nullable=False,
        default=MembershipStatus.INVITED,
    )
    job_title: Mapped[str | None] = mapped_column(String(120), nullable=True)

    organization: Mapped[Organization] = relationship(back_populates="memberships")
    user: Mapped[User] = relationship(back_populates="memberships")
    department: Mapped[Department | None] = relationship(  # type: ignore[name-defined]  # noqa: F821
        back_populates="memberships",
        foreign_keys=[department_id],
    )
