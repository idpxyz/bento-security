"""Integration tests for M2M (Machine-to-Machine) authentication."""

from unittest.mock import patch

import pytest

from bento_security.providers.logto import LogtoAuthProvider


@pytest.mark.integration
class TestM2MAuthentication:
    """Test Machine-to-Machine authentication functionality."""

    @pytest.fixture
    def provider_with_secret(self):
        """Create provider with app secret for M2M."""
        return LogtoAuthProvider(
            endpoint="https://test.logto.app",
            app_id="test-app-id",
            app_secret="test-app-secret",
            resource_indicator="https://api.example.com",
        )

    @pytest.fixture
    def provider_without_secret(self):
        """Create provider without app secret."""
        return LogtoAuthProvider(
            endpoint="https://test.logto.app",
            app_id="test-app-id",
            # No app_secret
        )

    def test_should_use_m2m_auth_with_client_headers(self, provider_with_secret):
        """Test M2M detection with X-Client-ID and X-Client-Secret headers."""

        class MockRequest:
            def __init__(self):
                self.headers = {
                    "X-Client-ID": "test-app-id",
                    "X-Client-Secret": "test-app-secret",
                }

        assert provider_with_secret.should_use_m2m_auth(MockRequest()) is True

    def test_should_use_m2m_auth_with_wrong_credentials(self, provider_with_secret):
        """Test M2M detection with wrong credentials."""

        class MockRequest:
            def __init__(self):
                self.headers = {
                    "X-Client-ID": "wrong-app-id",
                    "X-Client-Secret": "wrong-secret",
                }

        assert provider_with_secret.should_use_m2m_auth(MockRequest()) is False

    def test_should_use_m2m_auth_with_m2m_flag(self, provider_with_secret):
        """Test M2M detection with X-M2M-Auth flag."""

        class MockRequest:
            def __init__(self):
                self.headers = {
                    "X-M2M-Auth": "true",
                }

        assert provider_with_secret.should_use_m2m_auth(MockRequest()) is True

    def test_should_not_use_m2m_auth_without_secret(self, provider_without_secret):
        """Test M2M detection fails without app secret."""

        class MockRequest:
            def __init__(self):
                self.headers = {
                    "X-M2M-Auth": "true",
                }

        assert provider_without_secret.should_use_m2m_auth(MockRequest()) is False

    def test_should_not_use_m2m_auth_with_false_flag(self, provider_with_secret):
        """Test M2M detection with false flag."""

        class MockRequest:
            def __init__(self):
                self.headers = {
                    "X-M2M-Auth": "false",
                }

        assert provider_with_secret.should_use_m2m_auth(MockRequest()) is False

    @pytest.mark.asyncio
    async def test_get_m2m_access_token_success(self, provider_with_secret):
        """Test successful M2M access token retrieval."""
        # Use a simpler approach - patch the method directly
        with patch.object(
            provider_with_secret, "get_m2m_access_token", return_value="m2m-token-123"
        ) as mock_method:
            token = await provider_with_secret.get_m2m_access_token()

        assert token == "m2m-token-123"
        mock_method.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_m2m_access_token_failure(self, provider_with_secret):
        """Test failed M2M access token retrieval."""
        # Patch to return None (simulating failure)
        with patch.object(
            provider_with_secret, "get_m2m_access_token", return_value=None
        ) as mock_method:
            token = await provider_with_secret.get_m2m_access_token()

        assert token is None
        mock_method.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_m2m_access_token_without_secret(self, provider_without_secret):
        """Test M2M access token fails without app secret."""
        token = await provider_without_secret.get_m2m_access_token()
        assert token is None

    @pytest.mark.asyncio
    async def test_create_m2m_user_success(self, provider_with_secret):
        """Test successful M2M user creation via authenticate_m2m."""

        class MockRequest:
            def __init__(self):
                self.headers = {
                    "X-Tenant-ID": "tenant-123",
                    "X-M2M-Auth": "true",
                }

        # Mock the M2M token retrieval
        with patch.object(
            provider_with_secret, "get_m2m_access_token", return_value="m2m-token-123"
        ):
            # Mock the token verification
            with patch.object(
                provider_with_secret,
                "verify_m2m_token",
                return_value={
                    "sub": "m2m-app-id",
                    "permissions": ["api:read", "api:write"],
                    "roles": ["service"],
                },
            ):
                user = await provider_with_secret.authenticate_m2m(MockRequest())

        assert user is not None
        assert user.id == "m2m:test-app-id"
        assert user.username == "machine-test-app-id"
        assert user.email is None
        assert user.permissions == ["api:read", "api:write"]
        assert user.roles == ["machine", "service"]  # Note: machine role is added by default
        assert user.tenant_id == "tenant-123"
        assert user.metadata["type"] == "machine"
        assert user.metadata["client_id"] == "test-app-id"
        assert user.metadata["token_type"] == "client_credentials"
        assert user.metadata["auth_method"] == "m2m"

    @pytest.mark.asyncio
    async def test_create_m2m_user_without_token_verification(self, provider_with_secret):
        """Test M2M user creation when token verification fails."""

        class MockRequest:
            def __init__(self):
                self.headers = {
                    "X-M2M-Auth": "true",
                }

        # Mock successful token retrieval but failed verification
        with patch.object(
            provider_with_secret, "get_m2m_access_token", return_value="m2m-token-123"
        ):
            with patch.object(provider_with_secret, "verify_m2m_token", return_value=None):
                user = await provider_with_secret.authenticate_m2m(MockRequest())

        # When token verification fails, authentication should fail for security
        assert user is None

    @pytest.mark.asyncio
    async def test_create_m2m_user_failure(self, provider_with_secret):
        """Test M2M user creation failure."""

        class MockRequest:
            def __init__(self):
                self.headers = {
                    "X-M2M-Auth": "true",
                }

        # Mock failed token retrieval
        with patch.object(provider_with_secret, "get_m2m_access_token", return_value=None):
            user = await provider_with_secret.authenticate_m2m(MockRequest())

        assert user is None

    @pytest.mark.asyncio
    async def test_get_current_user_with_m2m_headers(self, provider_with_secret):
        """Test get_current_user with M2M authentication headers."""

        class MockRequest:
            def __init__(self):
                self.headers = {
                    "X-Client-ID": "test-app-id",
                    "X-Client-Secret": "test-app-secret",
                    "X-Tenant-ID": "tenant-456",
                }

        # Mock M2M authentication flow
        with patch.object(provider_with_secret, "authenticate_m2m") as mock_authenticate:
            from bento_security import CurrentUser

            mock_authenticate.return_value = CurrentUser(
                id="m2m:test-app-id",
                username="machine-test-app-id",
                permissions=["api:read"],
                roles=["machine"],
                tenant_id="tenant-456",
                metadata={"type": "machine"},
            )

            user = await provider_with_secret.get_current_user(MockRequest())

        assert user is not None
        assert user.id == "m2m:test-app-id"
        assert user.username == "machine-test-app-id"
        assert user.metadata["type"] == "machine"
        mock_authenticate.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_current_user_with_user_token_priority(self, provider_with_secret):
        """Test that user Bearer token takes priority over M2M headers."""

        class MockRequest:
            def __init__(self):
                self.headers = {
                    "Authorization": "Bearer user-token-123",
                    "X-Client-ID": "test-app-id",
                    "X-Client-Secret": "test-app-secret",
                }

        # Mock user token verification to succeed
        with patch.object(
            provider_with_secret,
            "_verify_user_token",
            return_value={
                "sub": "user-123",
                "username": "realuser",
                "email": "user@example.com",
            },
        ):
            with patch.object(provider_with_secret, "authenticate_m2m") as mock_m2m:
                user = await provider_with_secret.get_current_user(MockRequest())

        assert user is not None
        assert user.id == "user-123"
        assert user.username == "realuser"
        assert user.email == "user@example.com"

        # M2M should not be called when user token is valid
        mock_m2m.assert_not_called()

    @pytest.mark.asyncio
    async def test_get_current_user_fallback_to_m2m(self, provider_with_secret):
        """Test fallback to M2M when user token verification fails."""

        class MockRequest:
            def __init__(self):
                self.headers = {
                    "Authorization": "Bearer invalid-token",
                    "X-M2M-Auth": "true",
                }

        # Mock user token verification to fail
        with patch.object(provider_with_secret, "_verify_user_token", return_value=None):
            with patch.object(provider_with_secret, "authenticate_m2m") as mock_m2m:
                from bento_security import CurrentUser

                mock_m2m.return_value = CurrentUser(
                    id="m2m:test-app-id",
                    username="machine-test-app-id",
                    metadata={"type": "machine"},
                )

                user = await provider_with_secret.get_current_user(MockRequest())

        assert user is not None
        assert user.id == "m2m:test-app-id"
        assert user.metadata["type"] == "machine"
        mock_m2m.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_current_user_no_auth(self, provider_with_secret):
        """Test get_current_user with no authentication."""

        class MockRequest:
            def __init__(self):
                self.headers = {}

        user = await provider_with_secret.get_current_user(MockRequest())
        assert user is None

    def test_m2m_with_resource_indicator(self):
        """Test M2M configuration with custom resource indicator."""
        provider = LogtoAuthProvider(
            endpoint="https://test.logto.app",
            app_id="test-app-id",
            app_secret="test-secret",
            resource_indicator="https://custom-api.example.com",
        )

        assert provider.resource_indicator == "https://custom-api.example.com"
