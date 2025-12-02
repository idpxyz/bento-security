"""FastAPI integration for bento-security."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..core.context import SecurityContext
from ..providers.base import AuthProvider

if TYPE_CHECKING:
    from fastapi import FastAPI, Request


def add_security_middleware(
    app: FastAPI,
    auth_provider: AuthProvider,
    *,
    add_user_header: bool = True,
    add_tenant_header: bool = True,
    error_on_auth_failure: bool = False,
):
    """Add security middleware to FastAPI application.

    This middleware automatically extracts user and tenant information
    from requests and sets up the security context.

    Args:
        app: FastAPI application instance
        auth_provider: Authentication provider to use
        add_user_header: Whether to add X-User-ID header to responses (default: True)
        add_tenant_header: Whether to add X-Tenant-ID header to responses (default: True)
        error_on_auth_failure: Whether to raise error on auth failure (default: False)

    Example:
        from fastapi import FastAPI
        from bento_security.fastapi import add_security_middleware
        from bento_security.providers.logto import LogtoAuthProvider

        app = FastAPI()

        auth_provider = LogtoAuthProvider(
            endpoint="https://your-app.logto.app",
            app_id="your-app-id"
        )

        # Simple usage
        add_security_middleware(app, auth_provider)

        # With custom configuration
        add_security_middleware(
            app,
            auth_provider,
            add_user_header=True,
            error_on_auth_failure=True,
        )
    """

    @app.middleware("http")
    async def security_middleware(request: Request, call_next):  # noqa: F841  # type: ignore
        """Security middleware that sets up authentication context."""

        user = None
        tenant = None

        try:
            user = await auth_provider.get_current_user(request)
            tenant = await auth_provider.get_current_tenant(request)
        except Exception:
            if error_on_auth_failure:
                # Re-raise the error if configured to do so
                raise
            # Otherwise continue without user context

        # Set security context
        user_token = SecurityContext.set_current_user(user)
        tenant_token = SecurityContext.set_current_tenant(tenant)

        try:
            response = await call_next(request)

            # Add security headers based on configuration
            if add_user_header and user:
                response.headers["X-User-ID"] = user.id
            if add_tenant_header and tenant:
                response.headers["X-Tenant-ID"] = tenant.id

            # Add authentication status header
            response.headers["X-Authenticated"] = "true" if user else "false"

            return response
        finally:
            # Always clean up context
            SecurityContext.reset_user_context(user_token)
            SecurityContext.reset_tenant_context(tenant_token)


# ============================================================
# FastAPI dependency functions
# ============================================================
def get_current_user_dependency():
    """FastAPI dependency to get current user.

    Returns:
        Current authenticated user

    Raises:
        UnauthorizedError: If no user is authenticated

    Example:
        from fastapi import Depends
        from bento_security.fastapi import get_current_user_dependency
        from bento_security.models import CurrentUser

        @router.get("/profile")
        async def get_profile(
            current_user: CurrentUser = Depends(get_current_user_dependency())
        ):
            return {"user_id": current_user.id}
    """

    def _get_current_user():
        return SecurityContext.current_user()

    return _get_current_user


def get_current_user_optional_dependency():
    """FastAPI dependency to optionally get current user.

    Returns:
        Current user or None if not authenticated
    """

    def _get_current_user_optional():
        return SecurityContext.current_user_or_none()

    return _get_current_user_optional


def get_current_tenant_dependency():
    """FastAPI dependency to get current tenant.

    Returns:
        Current tenant or None if not in multi-tenant context
    """

    def _get_current_tenant():
        return SecurityContext.current_tenant()

    return _get_current_tenant
