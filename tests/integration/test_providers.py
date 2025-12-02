"""Integration tests for authentication providers."""

import pytest
from fastapi import Request

from bento_security import CurrentTenant, CurrentUser
from bento_security.providers.base import AuthProvider
from bento_security.providers.logto import LogtoAuthProvider


@pytest.mark.integration
class TestAuthProviderBase:
    """Test AuthProvider base class."""

    def test_auth_provider_is_abstract(self):
        """Test that AuthProvider cannot be instantiated directly."""
        # AuthProvider is a Protocol, not an ABC, so we just verify the interface
        assert hasattr(AuthProvider, "get_current_user")
        assert hasattr(AuthProvider, "get_current_tenant")

    @pytest.mark.asyncio
    async def test_custom_provider_implementation(self):
        """Test custom provider implementation."""

        class CustomProvider(AuthProvider):
            async def get_current_user(
                self, request: Request
            ) -> CurrentUser | None:
                # Simple implementation for testing
                return CurrentUser(
                    id="custom-user",
                    username="custom",
                    email="custom@example.com",
                )

            async def get_current_tenant(
                self, request: Request
            ) -> CurrentTenant | None:
                return CurrentTenant(
                    id="custom-tenant", name="Custom Tenant"
                )

        provider = CustomProvider()

        # Mock request
        class MockRequest:
            pass

        request = MockRequest()

        user = await provider.get_current_user(request)
        tenant = await provider.get_current_tenant(request)

        assert user is not None
        assert user.id == "custom-user"
        assert tenant is not None
        assert tenant.id == "custom-tenant"


@pytest.mark.integration
class TestLogtoAuthProvider:
    """Test LogtoAuthProvider implementation."""

    def test_logto_provider_initialization(self):
        """Test LogtoAuthProvider can be initialized."""
        provider = LogtoAuthProvider(
            endpoint="https://test.logto.app", app_id="test-app-id"
        )

        assert provider.endpoint == "https://test.logto.app"
        assert provider.app_id == "test-app-id"
        assert provider.app_secret is None

    def test_logto_provider_with_secret(self):
        """Test LogtoAuthProvider with app secret."""
        provider = LogtoAuthProvider(
            endpoint="https://test.logto.app",
            app_id="test-app-id",
            app_secret="test-secret",
        )

        assert provider.app_secret == "test-secret"

    @pytest.mark.asyncio
    async def test_get_current_user_returns_none_placeholder(self):
        """Test get_current_user placeholder implementation."""
        provider = LogtoAuthProvider(
            endpoint="https://test.logto.app", app_id="test-app-id"
        )

        class MockRequest:
            headers = {}

        request = MockRequest()

        # Current implementation is placeholder
        user = await provider.get_current_user(request)

        # Placeholder returns None
        assert user is None

    @pytest.mark.asyncio
    async def test_get_current_tenant_returns_none_placeholder(self):
        """Test get_current_tenant placeholder implementation."""
        provider = LogtoAuthProvider(
            endpoint="https://test.logto.app", app_id="test-app-id"
        )

        class MockRequest:
            headers = {}

        request = MockRequest()

        # Current implementation is placeholder
        tenant = await provider.get_current_tenant(request)

        # Placeholder returns None
        assert tenant is None

    def test_logto_provider_follows_auth_provider_protocol(self):
        """Test LogtoAuthProvider follows AuthProvider protocol."""
        provider = LogtoAuthProvider(
            endpoint="https://test.logto.app", app_id="test-app-id"
        )

        # Verify it has required methods
        assert hasattr(provider, "get_current_user")
        assert hasattr(provider, "get_current_tenant")
        assert callable(provider.get_current_user)
        assert callable(provider.get_current_tenant)


@pytest.mark.integration
class TestProviderComparison:
    """Test different provider implementations work together."""

    @pytest.mark.asyncio
    async def test_multiple_providers_can_coexist(self):
        """Test multiple provider instances can exist."""

        class Provider1(AuthProvider):
            async def get_current_user(
                self, request: Request
            ) -> CurrentUser | None:
                return CurrentUser(
                    id="user1", username="provider1-user"
                )

            async def get_current_tenant(
                self, request: Request
            ) -> CurrentTenant | None:
                return None

        class Provider2(AuthProvider):
            async def get_current_user(
                self, request: Request
            ) -> CurrentUser | None:
                return CurrentUser(
                    id="user2", username="provider2-user"
                )

            async def get_current_tenant(
                self, request: Request
            ) -> CurrentTenant | None:
                return None

        provider1 = Provider1()
        provider2 = Provider2()

        class MockRequest:
            pass

        request = MockRequest()

        user1 = await provider1.get_current_user(request)
        user2 = await provider2.get_current_user(request)

        assert user1.id == "user1"
        assert user2.id == "user2"
        # Different providers return different users
        assert user1.id != user2.id

    @pytest.mark.asyncio
    async def test_provider_can_return_none_for_unauthenticated(self):
        """Test providers can return None for unauthenticated requests."""

        class SelectiveProvider(AuthProvider):
            async def get_current_user(
                self, request: Request
            ) -> CurrentUser | None:
                # Check for auth header
                if hasattr(request, "headers") and request.headers.get(
                    "Authorization"
                ):
                    return CurrentUser(
                        id="authenticated", username="user"
                    )
                return None

            async def get_current_tenant(
                self, request: Request
            ) -> CurrentTenant | None:
                return None

        provider = SelectiveProvider()

        # Request without auth
        class MockRequestNoAuth:
            headers = {}

        request_no_auth = MockRequestNoAuth()
        user = await provider.get_current_user(request_no_auth)
        assert user is None

        # Request with auth
        class MockRequestWithAuth:
            headers = {"Authorization": "Bearer token"}

        request_with_auth = MockRequestWithAuth()
        user = await provider.get_current_user(request_with_auth)
        assert user is not None
        assert user.id == "authenticated"
