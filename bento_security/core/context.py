"""Security context management using contextvars."""

from __future__ import annotations

from contextvars import ContextVar

from .models import CurrentTenant, CurrentUser, UnauthorizedError

# Context variables for storing current security context
_current_user: ContextVar[CurrentUser | None] = ContextVar(
    "current_user",
    default=None
)
_current_tenant: ContextVar[CurrentTenant | None] = ContextVar(
    "current_tenant",
    default=None
)


class SecurityContext:
    """Manages the current security context using contextvars.

    This class provides thread-safe access to the current authenticated user
    and tenant information throughout the application.
    """

    @classmethod
    def current_user(cls) -> CurrentUser:
        """Get the current authenticated user.

        Returns:
            Current user information

        Raises:
            UnauthorizedError: If no user is authenticated
        """
        user = _current_user.get()
        if not user:
            raise UnauthorizedError(
                "No authenticated user in current context"
            )
        return user

    @classmethod
    def current_user_or_none(cls) -> CurrentUser | None:
        """Get the current user without raising exception if not auth.

        Returns:
            Current user information or None if not authenticated
        """
        return _current_user.get()

    @classmethod
    def current_tenant(cls) -> CurrentTenant | None:
        """Get the current tenant.

        Returns:
            Current tenant information or None if not in multi-tenant context
        """
        return _current_tenant.get()

    @classmethod
    def is_authenticated(cls) -> bool:
        """Check if a user is currently authenticated.

        Returns:
            True if a user is authenticated, False otherwise
        """
        return _current_user.get() is not None

    @classmethod
    def has_permission(cls, permission: str) -> bool:
        """Check if the current user has a specific permission.

        Args:
            permission: The permission to check

        Returns:
            True if the user has the permission, False otherwise
        """
        user = _current_user.get()
        return bool(user and user.has_permission(permission))

    @classmethod
    def has_any_permission(cls, permissions: list[str]) -> bool:
        """Check if current user has any of the specified permissions.

        Args:
            permissions: List of permissions to check

        Returns:
            True if the user has any of the permissions, False otherwise
        """
        user = _current_user.get()
        return bool(user and user.has_any_permission(permissions))

    @classmethod
    def has_all_permissions(cls, permissions: list[str]) -> bool:
        """Check if current user has all of the specified permissions.

        Args:
            permissions: List of permissions to check

        Returns:
            True if the user has all permissions, False otherwise
        """
        user = _current_user.get()
        return bool(user and user.has_all_permissions(permissions))

    @classmethod
    def has_role(cls, role: str) -> bool:
        """Check if the current user has a specific role.

        Args:
            role: The role to check

        Returns:
            True if the user has the role, False otherwise
        """
        user = _current_user.get()
        return bool(user and user.has_role(role))

    @classmethod
    def set_current_user(cls, user: CurrentUser | None):
        """Set the current user context.

        Args:
            user: User to set as current, or None to clear

        Returns:
            Context token that can be used to reset the context
        """
        return _current_user.set(user)

    @classmethod
    def set_current_tenant(cls, tenant: CurrentTenant | None):
        """Set the current tenant context.

        Args:
            tenant: Tenant to set as current, or None to clear

        Returns:
            Context token that can be used to reset the context
        """
        return _current_tenant.set(tenant)

    @classmethod
    def reset_user_context(cls, token):
        """Reset the user context to its previous state.

        Args:
            token: Token returned by set_current_user
        """
        _current_user.reset(token)

    @classmethod
    def reset_tenant_context(cls, token):
        """Reset the tenant context to its previous state.

        Args:
            token: Token returned by set_current_tenant
        """
        _current_tenant.reset(token)

    @classmethod
    def clear_context(cls):
        """Clear all security context.

        This is useful for testing or when manually managing context.
        """
        _current_user.set(None)
        _current_tenant.set(None)
