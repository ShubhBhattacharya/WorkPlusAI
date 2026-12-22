"""Shared Pytest fixtures using in-memory SQLite (non-PostgreSQL unit testing).

NOTE: SQLite verifies ORM mappings, constraints, cascades, and application-layer
tenant scoping. It does NOT verify PostgreSQL-native RLS enforcement or JSONB/TIMESTAMPTZ
runtime behavior — those require a live PostgreSQL instance in Phase 2B.
"""

from __future__ import annotations

from collections.abc import Generator

import pytest
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.core.enums import MembershipStatus, UserRole
from app.core.tenant import TenantContext
from app.database.session import build_engine, get_session_factory
from app.models import Base
from app.models.organization import Membership, Organization, User
from app.repositories.organization import (
    MembershipRepository,
    OrganizationRepository,
    UserRepository,
)


@pytest.fixture()
def sqlite_engine() -> Generator[Engine, None, None]:
    engine = build_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    try:
        yield engine
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture()
def db_session(sqlite_engine: Engine) -> Generator[Session, None, None]:
    factory = get_session_factory(sqlite_engine)
    session = factory()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture()
def two_tenants(db_session: Session) -> dict[str, object]:
    """Create two isolated synthetic test organizations with distinct users."""
    org_repo = OrganizationRepository(db_session)
    user_repo = UserRepository(db_session)

    org_a: Organization = org_repo.create(name="Alpha Test Org", slug="alpha-test-org")
    org_b: Organization = org_repo.create(name="Beta Test Org", slug="beta-test-org")

    user_a: User = user_repo.create(email="alice@alpha.example", full_name="Alice Tester")
    user_b: User = user_repo.create(email="bob@beta.example", full_name="Bob Tester")

    ctx_a = TenantContext(organization_id=org_a.id, actor_user_id=user_a.id, actor_role=UserRole.OWNER)
    ctx_b = TenantContext(organization_id=org_b.id, actor_user_id=user_b.id, actor_role=UserRole.OWNER)

    mem_a: Membership = MembershipRepository(db_session, ctx_a).create(
        user_id=user_a.id,
        role=UserRole.OWNER,
        status=MembershipStatus.ACTIVE,
    )
    mem_b: Membership = MembershipRepository(db_session, ctx_b).create(
        user_id=user_b.id,
        role=UserRole.OWNER,
        status=MembershipStatus.ACTIVE,
    )

    db_session.commit()
    return {
        "org_a": org_a,
        "org_b": org_b,
        "user_a": user_a,
        "user_b": user_b,
        "mem_a": mem_a,
        "mem_b": mem_b,
        "ctx_a": ctx_a,
        "ctx_b": ctx_b,
    }
