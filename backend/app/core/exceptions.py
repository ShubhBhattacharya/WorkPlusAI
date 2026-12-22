"""Domain-level exceptions kept independent of HTTP transport details."""

from __future__ import annotations


class WorkPlusError(Exception):
    """Base exception for application domain errors."""


class ConfigurationError(WorkPlusError):
    """Raised when required configuration (such as DATABASE_URL) is missing or invalid."""


class TenantContextError(WorkPlusError):
    """Raised when a tenant-scoped operation lacks valid organization context."""


class TenantAccessError(WorkPlusError):
    """Raised when an operation attempts to access or link data across organizations."""


class ResourceNotFoundError(WorkPlusError):
    """Raised when a requested resource does not exist within the tenant scope."""
