"""Django integration for bento-security.

This module provides Django-specific adapters and middleware for authentication.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from ..core.abstractions import RequestLike, URLLike
from ..core.context import SecurityContext
from ..core.models import CurrentUser
from ..providers.base import AuthProvider

if TYPE_CHECKING:
    from django.http import HttpRequest, HttpResponse


class DjangoURLAdapter(URLLike):
    """Django URL to URLLike adapter."""

    def __init__(self, django_request: HttpRequest):
        """Initialize Django URL adapter.

        Args:
            django_request: Django HttpRequest object
        """
        self._request = django_request

    @property
    def scheme(self) -> str:
        """URL scheme (http or https)."""
        return self._request.scheme

    @property
    def hostname(self) -> str | None:
        """Hostname from request."""
        return self._request.get_host().split(":")[0]

    @property
    def port(self) -> int | None:
        """Port number."""
        host = self._request.get_host()
        if ":" in host:
            try:
                return int(host.split(":")[1])
            except (ValueError, IndexError):
                return None
        return 443 if self.scheme == "https" else 80

    @property
    def path(self) -> str:
        """URL path."""
        return self._request.path


class DjangoRequestAdapter(RequestLike):
    """Django HttpRequest to RequestLike adapter."""

    def __init__(self, django_request: HttpRequest):
        """Initialize Django request adapter.

        Args:
            django_request: Django HttpRequest object
        """
        self._request = django_request

    @property
    def headers(self):
        """Get request headers."""
        return self._request.headers

    @property
    def url(self) -> URLLike:
        """Get request URL."""
        return DjangoURLAdapter(self._request)


class SecurityMiddleware:
    """Django middleware for authentication.

    This middleware:
    1. Extracts authentication from request
    2. Sets up SecurityContext
    3. Attaches user to request.user

    Example:
        # settings.py
        MIDDLEWARE = [
            ...
            'bento_security.django.SecurityMiddleware',
            ...
        ]

        # Configure auth provider
        from bento_security.providers.logto import LogtoAuthProvider

        BENTO_AUTH_PROVIDER = LogtoAuthProvider(
            endpoint="https://your-app.logto.app",
            app_id="your-app-id",
            app_secret="your-secret",
            resource_indicator="https://api.example.com"
        )
    """

    def __init__(self, get_response: Callable):
        """Initialize middleware.

        Args:
            get_response: Django's get_response callable
        """
        self.get_response = get_response
        self._auth_provider: AuthProvider | None = None

    def _get_auth_provider(self) -> AuthProvider:
        """Get auth provider from Django settings.

        Returns:
            Configured AuthProvider instance

        Raises:
            ImportError: If Django is not installed
            AttributeError: If BENTO_AUTH_PROVIDER not configured
        """
        if self._auth_provider is None:
            try:
                from django.conf import settings

                self._auth_provider = settings.BENTO_AUTH_PROVIDER
            except ImportError as e:
                raise ImportError(
                    "Django is required for SecurityMiddleware. "
                    "Install it with: pip install bento-security[django]"
                ) from e
            except AttributeError as e:
                raise AttributeError(
                    "BENTO_AUTH_PROVIDER not configured in Django settings. "
                    "Please add it to your settings.py"
                ) from e
        return self._auth_provider

    async def __call__(self, request: HttpRequest) -> HttpResponse:
        """Process request.

        Args:
            request: Django HttpRequest

        Returns:
            HttpResponse from the view
        """
        auth_provider = self._get_auth_provider()

        # Adapt Django request to framework-agnostic interface
        request_adapter = DjangoRequestAdapter(request)

        # Get current user
        user = await auth_provider.get_current_user(request_adapter)

        # Set up security context
        if user:
            SecurityContext.set_current_user(user)
            # Also attach to Django request for convenience
            request.user = user
        else:
            # Create anonymous user
            request.user = None

        try:
            response = await self.get_response(request)
            return response
        finally:
            # Clean up context
            SecurityContext.clear()


def require_authentication(view_func: Callable) -> Callable:
    """Decorator to require authentication for a Django view.

    Example:
        from bento_security.django import require_authentication

        @require_authentication
        def my_view(request):
            user = request.user  # CurrentUser instance
            return JsonResponse({"user_id": user.id})

    Args:
        view_func: Django view function

    Returns:
        Wrapped view function that requires authentication
    """

    async def wrapper(request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        """Wrapper that checks authentication."""
        from django.http import JsonResponse

        if not hasattr(request, "user") or request.user is None:
            return JsonResponse({"detail": "Authentication required"}, status=401)

        return await view_func(request, *args, **kwargs)

    wrapper.__name__ = view_func.__name__
    wrapper.__doc__ = view_func.__doc__
    return wrapper


def require_permission(permission: str) -> Callable:
    """Decorator to require a specific permission.

    Example:
        from bento_security.django import require_permission

        @require_permission("product:create")
        def create_product(request):
            # Only users with "product:create" permission can access
            return JsonResponse({"status": "created"})

    Args:
        permission: Permission string to check

    Returns:
        Decorator function
    """

    def decorator(view_func: Callable) -> Callable:
        """Decorator that checks permission."""

        async def wrapper(request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
            """Wrapper that checks permission."""
            from django.http import JsonResponse

            user: CurrentUser | None = getattr(request, "user", None)

            if user is None:
                return JsonResponse({"detail": "Authentication required"}, status=401)

            if not user.has_permission(permission):
                return JsonResponse(
                    {"detail": f"Permission denied: {permission} required"}, status=403
                )

            return await view_func(request, *args, **kwargs)

        wrapper.__name__ = view_func.__name__
        wrapper.__doc__ = view_func.__doc__
        return wrapper

    return decorator


def get_current_user(request: HttpRequest) -> CurrentUser | None:
    """Get current user from request.

    Example:
        from bento_security.django import get_current_user

        def my_view(request):
            user = get_current_user(request)
            if user:
                return JsonResponse({"user_id": user.id})
            return JsonResponse({"error": "Not authenticated"}, status=401)

    Args:
        request: Django HttpRequest

    Returns:
        CurrentUser if authenticated, None otherwise
    """
    return getattr(request, "user", None)
