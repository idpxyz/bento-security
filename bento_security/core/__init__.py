"""Core functionality for bento-security.

This module contains the framework-agnostic core components:
- RequestLike, URLLike: Abstract interfaces for HTTP requests
- SecurityContext: Thread-safe security context management
- CurrentUser, CurrentTenant: Security models
"""

from .abstractions import (
    FastAPIRequestAdapter,
    FastAPIURLAdapter,
    RequestLike,
    URLLike,
)
from .context import SecurityContext
from .models import (
    CurrentTenant,
    CurrentUser,
    PermissionDeniedError,
    SecurityError,
    TenantAccessDeniedError,
    UnauthorizedError,
)

__all__ = [
    # Abstractions
    "RequestLike",
    "URLLike",
    "FastAPIRequestAdapter",
    "FastAPIURLAdapter",
    # Context
    "SecurityContext",
    # Models
    "CurrentUser",
    "CurrentTenant",
    "SecurityError",
    "UnauthorizedError",
    "PermissionDeniedError",
    "TenantAccessDeniedError",
]
