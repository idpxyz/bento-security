"""Framework integrations for bento-security.

This module provides adapters and middleware for different web frameworks:
- FastAPI: Middleware and dependencies
- Django: Middleware and decorators
- Flask: Middleware and decorators

Each integration is imported lazily to avoid requiring framework dependencies.
"""

# Lazy imports to avoid requiring all frameworks
__all__ = ["fastapi", "django", "flask"]
