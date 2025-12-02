"""Integration tests for FastAPI middleware."""

from typing import Any

import pytest
from fastapi import FastAPI, Request

from bento_security import (
    CurrentTenant,
    CurrentUser,
    SecurityContext,
    add_security_middleware,
    add_security_middleware_with_config,
)
from bento_security.fastapi import SecurityConfig
from bento_security.providers.base import AuthProvider


class MockAuthProvider(AuthProvider):
    """Mock authentication provider for testing."""

    def __init__(self, user: CurrentUser | None = None, tenant: CurrentTenant | None = None):
        self._user = user
        self._tenant = tenant

    async def get_current_user(self, request: Request) -> CurrentUser | None:
        """Return pre-configured user."""
        return self._user

    async def get_current_tenant(self, request: Request) -> CurrentTenant | None:
        """Return pre-configured tenant."""
        return self._tenant


@pytest.fixture
def app():
    """Create a FastAPI application for testing."""
    return FastAPI()


@pytest.fixture
def mock_user():
    """Create a mock user for testing."""
    return CurrentUser(
        id="test-user",
        username="testuser",
        email="test@example.com",
        permissions=["read", "write"],
        roles=["user"],
    )


@pytest.fixture
def mock_tenant():
    """Create a mock tenant for testing."""
    return CurrentTenant(
        id="test-tenant",
        name="Test Tenant",
        is_active=True,
    )


@pytest.mark.integration
class TestAddSecurityMiddleware:
    """Test add_security_middleware function."""

    @pytest.mark.asyncio
    async def test_middleware_sets_user_context(self, app, mock_user):
        """Test middleware sets user in SecurityContext."""
        provider = MockAuthProvider(user=mock_user)
        add_security_middleware(app, provider)

        @app.get("/test")
        async def test_endpoint():
            user = SecurityContext.current_user_or_none()
            return {"user_id": user.id if user else None}

        # Simulate request
        from fastapi.testclient import TestClient

        client = TestClient(app)
        response = client.get("/test")

        assert response.status_code == 200
        assert response.json()["user_id"] == "test-user"

    @pytest.mark.asyncio
    async def test_middleware_sets_tenant_context(self, app, mock_user, mock_tenant):
        """Test middleware sets tenant in SecurityContext."""
        provider = MockAuthProvider(user=mock_user, tenant=mock_tenant)
        add_security_middleware(app, provider)

        @app.get("/test")
        async def test_endpoint():
            tenant = SecurityContext.current_tenant()
            return {"tenant_id": tenant.id if tenant else None}

        from fastapi.testclient import TestClient

        client = TestClient(app)
        response = client.get("/test")

        assert response.status_code == 200
        assert response.json()["tenant_id"] == "test-tenant"

    @pytest.mark.asyncio
    async def test_middleware_handles_auth_failure_gracefully(self, app):
        """Test middleware handles authentication failure."""

        class FailingAuthProvider(AuthProvider):
            async def get_current_user(self, request: Request) -> CurrentUser | None:
                raise Exception("Auth failed")

            async def get_current_tenant(self, request: Request) -> CurrentTenant | None:
                return None

        provider = FailingAuthProvider()
        add_security_middleware(app, provider)

        @app.get("/test")
        async def test_endpoint():
            user = SecurityContext.current_user_or_none()
            return {"authenticated": user is not None}

        from fastapi.testclient import TestClient

        client = TestClient(app)
        response = client.get("/test")

        # Should not raise, should continue without user
        assert response.status_code == 200
        assert response.json()["authenticated"] is False

    @pytest.mark.asyncio
    async def test_middleware_adds_user_header(self, app, mock_user):
        """Test middleware adds X-User-ID header to response."""
        provider = MockAuthProvider(user=mock_user)
        add_security_middleware(app, provider)

        @app.get("/test")
        async def test_endpoint():
            return {"status": "ok"}

        from fastapi.testclient import TestClient

        client = TestClient(app)
        response = client.get("/test")

        assert response.status_code == 200
        assert response.headers.get("X-User-ID") == "test-user"

    @pytest.mark.asyncio
    async def test_middleware_context_cleanup(self, app, mock_user):
        """Test middleware cleans up context after request."""
        provider = MockAuthProvider(user=mock_user)
        add_security_middleware(app, provider)

        @app.get("/test")
        async def test_endpoint():
            return {"status": "ok"}

        from fastapi.testclient import TestClient

        client = TestClient(app)
        client.get("/test")

        # Context should be cleaned up after request
        assert SecurityContext.current_user_or_none() is None


@pytest.mark.integration
class TestAddSecurityMiddlewareWithConfig:
    """Test add_security_middleware_with_config function."""

    @pytest.mark.asyncio
    async def test_middleware_with_custom_config(self, app, mock_user, mock_tenant):
        """Test middleware with custom configuration."""
        provider = MockAuthProvider(user=mock_user, tenant=mock_tenant)
        config = SecurityConfig(
            auth_provider=provider,
            add_user_header=True,
            add_tenant_header=True,
            error_on_auth_failure=False,
        )
        add_security_middleware_with_config(app, config)

        @app.get("/test")
        async def test_endpoint():
            return {"status": "ok"}

        from fastapi.testclient import TestClient

        client = TestClient(app)
        response = client.get("/test")

        assert response.status_code == 200
        assert response.headers.get("X-User-ID") == "test-user"
        assert response.headers.get("X-Tenant-ID") == "test-tenant"
        assert response.headers.get("X-Authenticated") == "true"

    @pytest.mark.asyncio
    async def test_middleware_without_user_header(self, app, mock_user):
        """Test middleware without user header."""
        provider = MockAuthProvider(user=mock_user)
        config = SecurityConfig(
            auth_provider=provider,
            add_user_header=False,  # Disable user header
            add_tenant_header=False,
        )
        add_security_middleware_with_config(app, config)

        @app.get("/test")
        async def test_endpoint():
            return {"status": "ok"}

        from fastapi.testclient import TestClient

        client = TestClient(app)
        response = client.get("/test")

        assert response.status_code == 200
        assert "X-User-ID" not in response.headers
        assert "X-Tenant-ID" not in response.headers
        # X-Authenticated is always added
        assert response.headers.get("X-Authenticated") == "true"

    @pytest.mark.asyncio
    async def test_middleware_error_on_auth_failure_true(self, app):
        """Test middleware raises error when error_on_auth_failure=True."""

        class FailingAuthProvider(AuthProvider):
            async def get_current_user(self, request: Request) -> CurrentUser | None:
                raise ValueError("Auth failed")

            async def get_current_tenant(self, request: Request) -> CurrentTenant | None:
                return None

        provider = FailingAuthProvider()
        config = SecurityConfig(
            auth_provider=provider,
            error_on_auth_failure=True,  # Should raise
        )
        add_security_middleware_with_config(app, config)

        @app.get("/test")
        async def test_endpoint():
            return {"status": "ok"}

        from fastapi.testclient import TestClient

        client = TestClient(app, raise_server_exceptions=False)

        # Should raise internal server error
        response = client.get("/test")
        assert response.status_code == 500

    @pytest.mark.asyncio
    async def test_middleware_authenticated_header_false_when_no_user(self, app):
        """Test X-Authenticated header is false when no user."""
        provider = MockAuthProvider(user=None)
        config = SecurityConfig(auth_provider=provider)
        add_security_middleware_with_config(app, config)

        @app.get("/test")
        async def test_endpoint():
            return {"status": "ok"}

        from fastapi.testclient import TestClient

        client = TestClient(app)
        response = client.get("/test")

        assert response.status_code == 200
        assert response.headers.get("X-Authenticated") == "false"


@pytest.mark.integration
class TestFastAPIDependencies:
    """Test FastAPI dependency functions."""

    @pytest.mark.asyncio
    async def test_get_current_user_dependency(self, app, mock_user):
        """Test get_current_user_dependency."""
        from fastapi import Depends

        from bento_security.fastapi import get_current_user_dependency

        provider = MockAuthProvider(user=mock_user)
        add_security_middleware(app, provider)

        @app.get("/protected")
        async def protected_endpoint(
            current_user: CurrentUser = Depends(get_current_user_dependency()),
        ):
            return {"user_id": current_user.id}

        from fastapi.testclient import TestClient

        client = TestClient(app)
        response = client.get("/protected")

        assert response.status_code == 200
        assert response.json()["user_id"] == "test-user"

    @pytest.mark.asyncio
    async def test_get_current_user_optional_dependency(self, app):
        """Test get_current_user_optional_dependency."""
        from fastapi import Depends

        from bento_security.fastapi import get_current_user_optional_dependency

        provider = MockAuthProvider(user=None)
        add_security_middleware(app, provider)

        @app.get("/optional")
        async def optional_endpoint(
            current_user: CurrentUser | None = Depends(
                get_current_user_optional_dependency()
            ),
        ):
            return {"authenticated": current_user is not None}

        from fastapi.testclient import TestClient

        client = TestClient(app)
        response = client.get("/optional")

        assert response.status_code == 200
        assert response.json()["authenticated"] is False

    @pytest.mark.asyncio
    async def test_get_current_tenant_dependency(self, app, mock_user, mock_tenant):
        """Test get_current_tenant_dependency."""
        from fastapi import Depends

        from bento_security.fastapi import get_current_tenant_dependency

        provider = MockAuthProvider(user=mock_user, tenant=mock_tenant)
        add_security_middleware(app, provider)

        @app.get("/tenant")
        async def tenant_endpoint(
            current_tenant: CurrentTenant | None = Depends(
                get_current_tenant_dependency()
            ),
        ):
            return {
                "tenant_id": current_tenant.id if current_tenant else None
            }

        from fastapi.testclient import TestClient

        client = TestClient(app)
        response = client.get("/tenant")

        assert response.status_code == 200
        assert response.json()["tenant_id"] == "test-tenant"
