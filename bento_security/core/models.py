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

    def has_permission_for_resource(
        self, permission: str, resource_context: dict[str, Any] | None = None
    ) -> bool:
        """Check permission with resource-specific context (ABAC).

        This method implements simplified Attribute-Based Access Control (ABAC)
        by combining role-based permissions with resource attributes.

        Args:
            permission: Base permission to check (e.g., "product:read")
            resource_context: Resource attributes for context-aware checks
                - "owner_id": Resource owner user ID
                - "department": Resource department
                - "organization_id": Resource organization
                - "created_by": Resource creator user ID
                - "visibility": Resource visibility ("public", "private", "internal")
                - "tags": Resource tags for tag-based access

        Returns:
            True if user has permission for the specific resource context

        Example:
            # Basic permission check
            user.has_permission_for_resource("product:read")

            # Owner-based access
            user.has_permission_for_resource("product:update", {
                "owner_id": product.owner_id
            })

            # Department-based access
            user.has_permission_for_resource("report:view", {
                "department": report.department
            })

            # Multi-attribute access
            user.has_permission_for_resource("document:edit", {
                "owner_id": doc.owner_id,
                "department": doc.department,
                "visibility": doc.visibility
            })
        """
        # 1. First check if user has the base permission
        if not self.has_permission(permission):
            return False

        # 2. If no resource context, base permission is sufficient
        if not resource_context:
            return True

        # 3. Apply attribute-based rules

        # Owner-based access: user can access resources they own
        if "owner_id" in resource_context:
            if self.id == resource_context["owner_id"]:
                return True
            # Continue to other checks - owner is not the only way to access

        # Creator-based access: user can access resources they created
        if "created_by" in resource_context:
            if self.id == resource_context["created_by"]:
                return True

        # Department-based access: user can access resources in their department
        if "department" in resource_context and self.metadata:
            user_dept = self.metadata.get("department")
            if user_dept and user_dept == resource_context["department"]:
                return True

        # Organization-based access: user can access resources in their organization
        if "organization_id" in resource_context and self.metadata:
            user_org = self.metadata.get("organization_id")
            if user_org and user_org == resource_context["organization_id"]:
                return True

        # Visibility-based access
        if "visibility" in resource_context:
            visibility = resource_context["visibility"]

            # Public resources are accessible to everyone with base permission
            if visibility == "public":
                return True

            # Internal resources require organization membership
            if visibility == "internal" and self.metadata:
                user_org = self.metadata.get("organization_id")
                resource_org = resource_context.get("organization_id")
                if user_org and resource_org and user_org == resource_org:
                    return True

            # Private resources use other attribute checks (already done above)

        # Tag-based access: user can access resources with matching tags
        if "tags" in resource_context and self.metadata:
            resource_tags = set(resource_context["tags"])
            user_tags = set(self.metadata.get("access_tags", []))

            # If user has any matching access tags
            if resource_tags & user_tags:
                return True

        # Admin or super-user bypass (role-based override)
        if self.has_role("admin") or self.has_role("super_user"):
            return True

        # If none of the attribute rules match, deny access
        # This ensures that even with base permission,
        # context-specific access is properly controlled
        return False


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
