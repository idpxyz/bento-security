"""Security decorators for CQRS handlers."""

from __future__ import annotations

import functools
from typing import Any, TypeVar

from .core.context import SecurityContext
from .core.models import PermissionDeniedError, UnauthorizedError


# Import the original decorators from bento-core
# For demo purposes, always use fallback to avoid dependency issues
def _command_handler(cls):
    return cls


def _query_handler(cls):
    return cls


THandler = TypeVar("THandler")


class AuditLogger:
    """Simple audit logger for demonstration purposes."""

    @staticmethod
    def log_command_start(command: Any, user_id: str | None = None):
        """Log command execution start."""
        print(f"AUDIT: Command {command.__class__.__name__} started by user {user_id}")

    @staticmethod
    def log_command_success(command: Any, result: Any):
        """Log successful command execution."""
        print(f"AUDIT: Command {command.__class__.__name__} completed successfully")

    @staticmethod
    def log_command_error(command: Any, error: Exception):
        """Log failed command execution."""
        print(f"AUDIT: Command {command.__class__.__name__} failed: {error}")


def secured_command_handler(
    permissions: list[str] | None = None,
    require_auth: bool = True,
    audit: bool = True,
    roles: list[str] | None = None,
):
    """Decorator that adds security to command handlers.

    Args:
        permissions: List of required permissions
        require_auth: Whether authentication is required
        audit: Whether to enable audit logging
        roles: List of required roles

    Example:
        @secured_command_handler(
            permissions=["Products.Create"],
            audit=True
        )
        class CreateProductHandler(CommandHandler[...]):
            async def handle(self, command):
                # Security is automatically handled
                current_user = SecurityContext.current_user()
                # ... business logic
    """

    def decorator(cls):
        # Apply the original command_handler decorator first
        cls = _command_handler(cls)

        # Store security metadata
        cls.__security_permissions__ = permissions or []
        cls.__security_require_auth__ = require_auth
        cls.__security_audit__ = audit
        cls.__security_roles__ = roles or []

        # Wrap the execute method with security checks
        if hasattr(cls, "execute"):
            original_execute = cls.execute

            @functools.wraps(original_execute)
            async def secure_execute(self, command):
                # 1. Authentication check
                if require_auth and not SecurityContext.is_authenticated():
                    raise UnauthorizedError("Authentication required")

                # 2. Permission checks
                if permissions:
                    for perm in permissions:
                        if not SecurityContext.has_permission(perm):
                            raise PermissionDeniedError(perm)

                # 3. Role checks
                if roles:
                    current_user = SecurityContext.current_user()
                    for role in roles:
                        if not current_user.has_role(role):
                            raise PermissionDeniedError(f"Role required: {role}")

                # 4. Audit logging - start
                if audit:
                    user = SecurityContext.current_user_or_none()
                    user_id = user.id if user else None
                    AuditLogger.log_command_start(command, user_id)

                try:
                    # 5. Execute the original method
                    result = await original_execute(self, command)

                    # 6. Audit logging - success
                    if audit:
                        AuditLogger.log_command_success(command, result)

                    return result
                except Exception as e:
                    # 7. Audit logging - error
                    if audit:
                        AuditLogger.log_command_error(command, e)
                    raise

            cls.execute = secure_execute

        return cls

    return decorator


def secured_query_handler(
    permissions: list[str] | None = None,
    require_auth: bool = True,
    roles: list[str] | None = None,
):
    """Decorator that adds security to query handlers.

    Args:
        permissions: List of required permissions
        require_auth: Whether authentication is required
        roles: List of required roles

    Example:
        @secured_query_handler(
            permissions=["Products.Read"]
        )
        class GetProductHandler(QueryHandler[...]):
            async def handle(self, query):
                # Security is automatically handled
                current_user = SecurityContext.current_user()
                # ... query logic
    """

    def decorator(cls):
        # Apply the original query_handler decorator first
        cls = _query_handler(cls)

        # Store security metadata
        cls.__security_permissions__ = permissions or []
        cls.__security_require_auth__ = require_auth
        cls.__security_roles__ = roles or []

        # Wrap the execute method with security checks
        if hasattr(cls, "execute"):
            original_execute = cls.execute

            @functools.wraps(original_execute)
            async def secure_execute(self, query):
                # 1. Authentication check
                if require_auth and not SecurityContext.is_authenticated():
                    raise UnauthorizedError("Authentication required")

                # 2. Permission checks
                if permissions:
                    for perm in permissions:
                        if not SecurityContext.has_permission(perm):
                            raise PermissionDeniedError(perm)

                # 3. Role checks
                if roles:
                    current_user = SecurityContext.current_user()
                    for role in roles:
                        if not current_user.has_role(role):
                            raise PermissionDeniedError(f"Role required: {role}")

                # 4. Execute the original method (queries don't need audit by default)
                return await original_execute(self, query)

            cls.execute = secure_execute

        return cls

    return decorator


# Convenience functions for checking security in handlers
def require_permission(permission: str) -> None:
    """Require a specific permission in handler code.

    Args:
        permission: The required permission

    Raises:
        PermissionDeniedError: If user doesn't have permission
    """
    if not SecurityContext.has_permission(permission):
        raise PermissionDeniedError(permission)


def require_role(role: str) -> None:
    """Require a specific role in handler code.

    Args:
        role: The required role

    Raises:
        PermissionDeniedError: If user doesn't have role
    """
    user = SecurityContext.current_user()
    if not user.has_role(role):
        raise PermissionDeniedError(f"Role required: {role}")


def require_authentication() -> None:
    """Require authentication in handler code.

    Raises:
        UnauthorizedError: If user is not authenticated
    """
    if not SecurityContext.is_authenticated():
        raise UnauthorizedError("Authentication required")
