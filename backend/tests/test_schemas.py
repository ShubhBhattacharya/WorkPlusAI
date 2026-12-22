"""Tests for Pydantic v2 request/response schema validation."""

from __future__ import annotations

from datetime import UTC, date, datetime
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.core.enums import IntegrationStatus, UserRole
from app.models.platform import Integration
from app.schemas.organization import OrganizationCreate, UserCreate
from app.schemas.platform import IntegrationRead, WebsiteScanCreate
from app.schemas.work import DailyReportCreate


def test_organization_slug_validation() -> None:
    valid = OrganizationCreate(name="Acme Labs", slug="acme-labs")
    assert valid.slug == "acme-labs"

    with pytest.raises(ValidationError):
        OrganizationCreate(name="Acme Labs", slug="Invalid Slug!")


def test_user_email_validation() -> None:
    valid = UserCreate(email="dev@example.com", full_name="Dev User")
    assert valid.email == "dev@example.com"

    with pytest.raises(ValidationError):
        UserCreate(email="not-an-email", full_name="Dev User")


def test_daily_report_validation() -> None:
    valid = DailyReportCreate(
        report_date=date(2026, 12, 22),
        completed_work="Implemented database models and tests.",
        pending_work="Wire authentication in Phase 2B.",
    )
    assert valid.source_type.value == "form"

    with pytest.raises(ValidationError):
        DailyReportCreate(
            report_date=date(2026, 12, 22),
            completed_work="ok",
            pending_work="x",
        )


def test_website_scan_url_validation() -> None:
    valid = WebsiteScanCreate(
        target_url="https://example.com",
        authorization_confirmed=True,
    )
    assert valid.authorization_confirmed is True

    with pytest.raises(ValidationError):
        WebsiteScanCreate(target_url="ftp://example.com", authorization_confirmed=True)


def test_integration_read_excludes_secret_ref() -> None:
    now = datetime.now(UTC)
    orm_obj = Integration(
        id=uuid4(),
        organization_id=uuid4(),
        provider_key="sample-provider",
        display_name="Sample Provider",
        category="ai",
        status=IntegrationStatus.INACTIVE,
        config={"region": "local"},
        secret_ref="vault://internal/secret-key",
        created_at=now,
        updated_at=now,
    )
    schema = IntegrationRead.model_validate(orm_obj)
    dumped = schema.model_dump()
    assert "secret_ref" not in dumped
    assert "config" not in dumped
    assert len(UserRole) == 5
