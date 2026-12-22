"""Pydantic v2 schemas for organizations, users, and memberships."""

from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import MembershipStatus, UserRole
from app.schemas.common import TimestampedSchema


class OrganizationCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=200)
    slug: str = Field(min_length=2, max_length=100, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    industry: str | None = Field(default=None, max_length=100)
    size_band: str | None = Field(default=None, max_length=50)


class OrganizationRead(TimestampedSchema):
    name: str
    slug: str
    industry: str | None
    size_band: str | None
    is_active: bool


class UserCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    email: str = Field(min_length=5, max_length=320, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    full_name: str = Field(min_length=2, max_length=200)


class UserRead(TimestampedSchema):
    email: str
    full_name: str
    is_active: bool


class MembershipCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    user_id: UUID
    role: UserRole = UserRole.EMPLOYEE
    department_id: UUID | None = None
    job_title: str | None = Field(default=None, max_length=120)


class MembershipRead(TimestampedSchema):
    organization_id: UUID
    user_id: UUID
    department_id: UUID | None
    role: UserRole
    status: MembershipStatus
    job_title: str | None
