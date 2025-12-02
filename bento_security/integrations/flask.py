"""Flask integration for bento-security.

This module provides Flask-specific adapters and decorators for authentication.
"""

from __future__ import annotations

from collections.abc import Callable
from functools import wraps
from typing import TYPE_CHECKING, Any

from flask import g
from flask import request as flask_request

from ..core.abstractions import RequestLike, URLLike
from ..core.context import SecurityContext
from ..core.models import CurrentUser
from ..providers.base import AuthProvider

if TYPE_CHECKING:
    from flask import Flask, Response


class FlaskURLAdapter(URLLike):
    """Flask URL to URLLike adapter."""

    @property
    def scheme(self) -> str:
        """URL scheme (http or https)."""
        return flask_request.scheme

    @property
    def hostname(self) -> str | None:
        """Hostname from request."""
        return flask_request.host.split(":")[0]

    @property
    def port(self) -> int | None:
        """Port number."""
        host = flask_request.host
        if ":" in host:
            try:
                return int(host.split(":")[1])
            except (ValueError, IndexError):
                return None
        return 443 if self.scheme == "https" else 80

    @property
    def path(self) -> str:
        """URL path."""
        return flask_request.path


class FlaskRequestAdapter(RequestLike):
    """Flask Request to RequestLike adapter."""

    @property
    def headers(self):
        """Get request headers."""
        return flask_request.headers

    @property
    def url(self) -> URLLike:
        """Get request URL."""
        return FlaskURLAdapter()


def add_security_middleware(
    app: Flask, auth_provider: AuthProvider, error_on_auth_failure: bool = False
) -> None:
    """Add security middleware to Flask app.

    This middleware:
    1. Extracts authentication from request
    2. Sets up SecurityContext
    3. Stores user in flask.g.user

    Example:
        from flask import Flask
        from bento_security.flask import add_security_middleware
        from bento_security.providers.logto import LogtoAuthProvider

        app = Flask(__name__)

        auth_provider = LogtoAuthProvider(
            endpoint="https://your-app.logto.app",
            app_id="your-app-id",
            app_secret="your-secret",
            resource_indicator="https://api.example.com"
        )

        add_security_middleware(app, auth_provider)

    Args:
        app: Flask application instance
        auth_provider: Authentication provider
        error_on_auth_failure: Whether to return 401 on auth failure
    """

    @app.before_request
    async def load_user():
        """Load user before each request."""
        # Adapt Flask request to framework-agnostic interface
        request_adapter = FlaskRequestAdapter()

        # Get current user
        user = await auth_provider.get_current_user(request_adapter)

        # Set up security context
        if user:
            SecurityContext.set_current_user(user)
            g.user = user
        else:
            g.user = None

            if error_on_auth_failure:
                from flask import jsonify

                return jsonify({"detail": "Authentication required"}), 401

    @app.teardown_request
    def cleanup_security_context(exception=None):
        """Clean up security context after request."""
        SecurityContext.clear()


def require_authentication(f: Callable) -> Callable:
    """Decorator to require authentication for a Flask route.

    Example:
        from bento_security.flask import require_authentication

        @app.route("/protected")
        @require_authentication
        def protected_route():
            user = g.user  # CurrentUser instance
            return {"user_id": user.id}

    Args:
        f: Flask route function

    Returns:
        Wrapped function that requires authentication
    """

    @wraps(f)
    async def decorated_function(*args: Any, **kwargs: Any) -> Response:
        """Wrapper that checks authentication."""
        from flask import jsonify

        user: CurrentUser | None = getattr(g, "user", None)

        if user is None:
            return jsonify({"detail": "Authentication required"}), 401

        return await f(*args, **kwargs)

    return decorated_function


def require_permission(permission: str) -> Callable:
    """Decorator to require a specific permission.

    Example:
        from bento_security.flask import require_permission

        @app.route("/products", methods=["POST"])
        @require_permission("product:create")
        def create_product():
            # Only users with "product:create" permission can access
            return {"status": "created"}

    Args:
        permission: Permission string to check

    Returns:
        Decorator function
    """

    def decorator(f: Callable) -> Callable:
        """Decorator that checks permission."""

        @wraps(f)
        async def decorated_function(*args: Any, **kwargs: Any) -> Response:
            """Wrapper that checks permission."""
            from flask import jsonify

            user: CurrentUser | None = getattr(g, "user", None)

            if user is None:
                return jsonify({"detail": "Authentication required"}), 401

            if not user.has_permission(permission):
                return jsonify({"detail": f"Permission denied: {permission} required"}), 403

            return await f(*args, **kwargs)

        return decorated_function

    return decorator


def require_role(role: str) -> Callable:
    """Decorator to require a specific role.

    Example:
        from bento_security.flask import require_role

        @app.route("/admin")
        @require_role("admin")
        def admin_panel():
            # Only users with "admin" role can access
            return {"status": "admin panel"}

    Args:
        role: Role string to check

    Returns:
        Decorator function
    """

    def decorator(f: Callable) -> Callable:
        """Decorator that checks role."""

        @wraps(f)
        async def decorated_function(*args: Any, **kwargs: Any) -> Response:
            """Wrapper that checks role."""
            from flask import jsonify

            user: CurrentUser | None = getattr(g, "user", None)

            if user is None:
                return jsonify({"detail": "Authentication required"}), 401

            if not user.has_role(role):
                return jsonify({"detail": f"Role required: {role}"}), 403

            return await f(*args, **kwargs)

        return decorated_function

    return decorator


def get_current_user() -> CurrentUser | None:
    """Get current user from Flask g object.

    Example:
        from bento_security.flask import get_current_user

        @app.route("/me")
        def get_me():
            user = get_current_user()
            if user:
                return {"user_id": user.id, "username": user.username}
            return {"error": "Not authenticated"}, 401

    Returns:
        CurrentUser if authenticated, None otherwise
    """
    return getattr(g, "user", None)
