"""Bento Security - Framework-agnostic authentication and authorization."""

- Multi-tenant support
- Framework-agnostic core with adapters for popular frameworks
"""

# Core components
from .core import (
    CurrentTenant,
    CurrentUser,
    FastAPIRequestAdapter,
    FastAPIURLAdapter,
    PermissionDeniedError,
    RequestLike,
    SecurityContext,
    SecurityError,
    TenantAccessDeniedError,
    UnauthorizedError,
    URLLike,
)

# Decorators (main API)
from .decorators import secured_command_handler, secured_query_handler

# Providers
from .providers import AuthProvider, LogtoAuthProvider

# Permissions
from .permissions.definitions import ProductPermissions, OrderPermissions, SystemPermissions

# Framework integrations (imported lazily to avoid dependencies)
try:
    from .integrations.fastapi import add_security_middleware as add_fastapi_security
except ImportError:
    add_fastapi_security = None  # type: ignore

try:
    from .integrations import django
except ImportError:
    django = None  # type: ignore

try:
    from .integrations import flask
except ImportError:
    flask = None  # type: ignore

__version__ = "0.1.0"

__all__ = [
    # Abstractions
    "RequestLike",
    "URLLike",
    # Context management
    "SecurityContext",
    # Decorators
    "secured_command_handler",
    "secured_query_handler",
    # Framework integrations
    "add_fastapi_security",
    "django",
    "flask",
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
    # Permissions
    "ProductPermissions",
    "OrderPermissions", 
    "SystemPermissions",
]
