"""Bento Security - Optional security module for Bento Framework.

This module provides authentication and authorization capabilities
for CQRS handlers in Bento Framework applications.
"""

from .context import SecurityContext
from .decorators import secured_command_handler, secured_query_handler
from .fastapi import add_security_middleware
from .models import (
    CurrentTenant,
    CurrentUser,
    PermissionDeniedError,
    SecurityError,
    TenantAccessDeniedError,
    UnauthorizedError,
)
from .providers import AuthProvider, LogtoAuthProvider

__version__ = "0.1.0"

__all__ = [
    # Context management
    "SecurityContext",
    # Decorators
    "secured_command_handler",
    "secured_query_handler",
    # FastAPI integration
    "add_security_middleware",
    # Models
    "CurrentUser",
    "CurrentTenant",
    "SecurityError",
    "UnauthorizedError",
    "PermissionDeniedError",
    "TenantAccessDeniedError",
    # Providers
    "AuthProvider",
    "LogtoAuthProvider",
]
