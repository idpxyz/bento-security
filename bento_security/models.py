"""Security models and data structures."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class CurrentUser:
    """Current authenticated user information."""

    id: str
    username: str
    email: str | None = None
    permissions: list[str] | None = None
    roles: list[str] | None = None
    tenant_id: str | None = None
    metadata: dict[str, Any] | None = None

    def __post_init__(self):
        if self.permissions is None:
            self.permissions = []
        if self.roles is None:
            self.roles = []
        if self.metadata is None:
            self.metadata = {}

    def has_permission(self, permission: str) -> bool:
        """Check if user has specific permission."""
        if self.permissions is None:
            return False
        return permission in self.permissions

    def has_role(self, role: str) -> bool:
        """Check if user has specific role."""
        if self.roles is None:
            return False
        return role in self.roles

    def has_any_permission(self, permissions: list[str]) -> bool:
        """Check if user has any of the specified permissions."""
        if self.permissions is None:
            return False
        return any(perm in self.permissions for perm in permissions)

    def has_all_permissions(self, permissions: list[str]) -> bool:
        """Check if user has all of the specified permissions."""
        if self.permissions is None:
            return False
        return all(perm in self.permissions for perm in permissions)


@dataclass
class CurrentTenant:
    """Current tenant information for multi-tenant applications."""

    id: str
    name: str
    is_active: bool = True
    metadata: dict[str, Any] | None = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class SecurityError(Exception):
    """Base class for security-related errors."""

    pass


class UnauthorizedError(SecurityError):
    """Raised when user is not authenticated."""

    def __init__(self, message: str = "Authentication required"):
        super().__init__(message)


class PermissionDeniedError(SecurityError):
    """Raised when user lacks required permissions."""

    def __init__(self, permission: str | None = None):
        if permission:
            message = f"Permission denied: {permission}"
        else:
            message = "Permission denied"
        super().__init__(message)
        self.permission = permission


class TenantAccessDeniedError(SecurityError):
    """Raised when user lacks access to tenant."""

    def __init__(self, tenant_id: str):
        super().__init__(f"Access denied to tenant: {tenant_id}")
        self.tenant_id = tenant_id
