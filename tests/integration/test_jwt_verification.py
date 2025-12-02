"""Integration tests for JWT verification in LogtoAuthProvider."""

from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from bento_security.providers.logto import LogtoAuthProvider


def generate_rsa_keypair():
    """Generate RSA key pair for testing."""
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    public_key = private_key.public_key()
    return private_key, public_key


def create_test_jwt(
    private_key,
    app_id: str,
    endpoint: str,
    exp_delta: timedelta = timedelta(hours=1),
    **claims,
):
    """Create a test JWT token."""
    from datetime import timezone
    now = datetime.now(timezone.utc)
    payload = {
        "iss": f"{endpoint}/oidc",
        "aud": app_id,
        "exp": int((now + exp_delta).timestamp()),
        "iat": int(now.timestamp()),
        "sub": claims.get("sub", "user-123"),
        "username": claims.get("username", "testuser"),
        "email": claims.get("email", "test@example.com"),
        **claims,
    }

    # Add kid header for JWKS lookup
    headers = {"kid": "test-key-id"}
    return jwt.encode(payload, private_key, algorithm="RS256", headers=headers)


@pytest.mark.integration
class TestJWTVerification:
    """Test JWT verification functionality."""

    @pytest.fixture
    def rsa_keys(self):
        """Generate RSA key pair for testing."""
        return generate_rsa_keypair()

    @pytest.fixture
    def mock_jwks_client(self, rsa_keys):
        """Mock JWKS client."""
        _, public_key = rsa_keys

        class MockSigningKey:
            def __init__(self, key):
                self.key = key

        mock_client = MagicMock()
        mock_client.get_signing_key_from_jwt.return_value = MockSigningKey(
            public_key
        )
        return mock_client

    @pytest.mark.asyncio
    async def test_verify_valid_token(self, rsa_keys, mock_jwks_client):
        """Test verifying a valid JWT token."""
        private_key, _ = rsa_keys
        endpoint = "https://test.logto.app"
        app_id = "test-app-id"

        provider = LogtoAuthProvider(endpoint=endpoint, app_id=app_id)

        # Create valid token
        token = create_test_jwt(
            private_key,
            app_id,
            endpoint,
            username="alice",
            email="alice@example.com",
        )

        # Mock JWKS client
        with patch.object(
            provider, "_get_jwks_client", return_value=mock_jwks_client
        ):
            result = await provider._verify_logto_token(token)

        assert result is not None
        assert result["sub"] == "user-123"
        assert result["username"] == "alice"
        assert result["email"] == "alice@example.com"

    @pytest.mark.asyncio
    async def test_verify_expired_token(self, rsa_keys, mock_jwks_client):
        """Test verifying an expired JWT token."""
        private_key, _ = rsa_keys
        endpoint = "https://test.logto.app"
        app_id = "test-app-id"

        provider = LogtoAuthProvider(endpoint=endpoint, app_id=app_id)

        # Create expired token
        token = create_test_jwt(
            private_key,
            app_id,
            endpoint,
            exp_delta=timedelta(hours=-1),  # Expired 1 hour ago
        )

        # Mock JWKS client
        with patch.object(
            provider, "_get_jwks_client", return_value=mock_jwks_client
        ):
            result = await provider._verify_logto_token(token)

        # Should return None for expired token
        assert result is None

    @pytest.mark.asyncio
    async def test_verify_token_with_wrong_audience(
        self, rsa_keys, mock_jwks_client
    ):
        """Test verifying token with wrong audience."""
        private_key, _ = rsa_keys
        endpoint = "https://test.logto.app"
        app_id = "test-app-id"
        wrong_app_id = "wrong-app-id"

        provider = LogtoAuthProvider(endpoint=endpoint, app_id=app_id)

        # Create token with wrong audience
        token = create_test_jwt(private_key, wrong_app_id, endpoint)

        # Mock JWKS client
        with patch.object(
            provider, "_get_jwks_client", return_value=mock_jwks_client
        ):
            result = await provider._verify_logto_token(token)

        # Should return None for wrong audience
        assert result is None

    @pytest.mark.asyncio
    async def test_verify_token_with_wrong_issuer(
        self, rsa_keys, mock_jwks_client
    ):
        """Test verifying token with wrong issuer."""
        private_key, _ = rsa_keys
        endpoint = "https://test.logto.app"
        wrong_endpoint = "https://wrong.logto.app"
        app_id = "test-app-id"

        provider = LogtoAuthProvider(endpoint=endpoint, app_id=app_id)

        # Create token with wrong issuer
        token = create_test_jwt(private_key, app_id, wrong_endpoint)

        # Mock JWKS client
        with patch.object(
            provider, "_get_jwks_client", return_value=mock_jwks_client
        ):
            result = await provider._verify_logto_token(token)

        # Should return None for wrong issuer
        assert result is None

    @pytest.mark.asyncio
    async def test_verify_token_with_invalid_signature(self):
        """Test verifying token with invalid signature."""
        endpoint = "https://test.logto.app"
        app_id = "test-app-id"

        provider = LogtoAuthProvider(endpoint=endpoint, app_id=app_id)

        # Create token with one key, but verify with different key
        private_key1, _ = generate_rsa_keypair()
        _, public_key2 = generate_rsa_keypair()

        token = create_test_jwt(private_key1, app_id, endpoint)

        class MockSigningKey:
            def __init__(self, key):
                self.key = key

        mock_client = MagicMock()
        mock_client.get_signing_key_from_jwt.return_value = MockSigningKey(
            public_key2
        )

        # Mock JWKS client with different public key
        with patch.object(
            provider, "_get_jwks_client", return_value=mock_client
        ):
            result = await provider._verify_logto_token(token)

        # Should return None for invalid signature
        assert result is None

    @pytest.mark.asyncio
    async def test_get_current_user_with_valid_token(
        self, rsa_keys, mock_jwks_client
    ):
        """Test getting current user with valid token."""
        private_key, _ = rsa_keys
        endpoint = "https://test.logto.app"
        app_id = "test-app-id"

        provider = LogtoAuthProvider(endpoint=endpoint, app_id=app_id)

        # Create valid token with user info
        token = create_test_jwt(
            private_key,
            app_id,
            endpoint,
            sub="user-456",
            username="bob",
            email="bob@example.com",
            permissions=["read", "write"],
            roles=["admin"],
        )

        # Mock request with bearer token
        class MockRequest:
            headers = {"Authorization": f"Bearer {token}"}

        # Mock JWKS client
        with patch.object(
            provider, "_get_jwks_client", return_value=mock_jwks_client
        ):
            user = await provider.get_current_user(MockRequest())

        assert user is not None
        assert user.id == "user-456"
        assert user.username == "bob"
        assert user.email == "bob@example.com"
        assert user.permissions == ["read", "write"]
        assert user.roles == ["admin"]

    @pytest.mark.asyncio
    async def test_get_current_user_with_expired_token(
        self, rsa_keys, mock_jwks_client
    ):
        """Test getting current user with expired token."""
        private_key, _ = rsa_keys
        endpoint = "https://test.logto.app"
        app_id = "test-app-id"

        provider = LogtoAuthProvider(endpoint=endpoint, app_id=app_id)

        # Create expired token
        token = create_test_jwt(
            private_key,
            app_id,
            endpoint,
            exp_delta=timedelta(hours=-1),
        )

        # Mock request with bearer token
        class MockRequest:
            headers = {"Authorization": f"Bearer {token}"}

        # Mock JWKS client
        with patch.object(
            provider, "_get_jwks_client", return_value=mock_jwks_client
        ):
            user = await provider.get_current_user(MockRequest())

        # Should return None for expired token
        assert user is None

    def test_jwks_client_caching(self):
        """Test JWKS client caching mechanism."""
        endpoint = "https://test.logto.app"
        app_id = "test-app-id"

        provider = LogtoAuthProvider(
            endpoint=endpoint, app_id=app_id, jwks_cache_ttl=10
        )

        # First call creates client
        with patch("bento_security.providers.logto.PyJWKClient") as mock_jwk:
            client1 = provider._get_jwks_client()
            assert mock_jwk.called

        # Second call uses cached client
        with patch("bento_security.providers.logto.PyJWKClient") as mock_jwk:
            client2 = provider._get_jwks_client()
            assert not mock_jwk.called  # Should not create new client

        # Same client should be returned
        assert client1 is client2

    @pytest.mark.asyncio
    async def test_extract_bearer_token(self):
        """Test extracting bearer token from request."""
        from bento_security.providers.logto import extract_bearer_token

        # Valid bearer token
        class MockRequest1:
            headers = {"Authorization": "Bearer test-token-123"}

        token = extract_bearer_token(MockRequest1())
        assert token == "test-token-123"

        # No authorization header
        class MockRequest2:
            headers = {}

        token = extract_bearer_token(MockRequest2())
        assert token is None

        # Wrong auth scheme
        class MockRequest3:
            headers = {"Authorization": "Basic some-credentials"}

        token = extract_bearer_token(MockRequest3())
        assert token is None

    @pytest.mark.asyncio
    async def test_get_current_tenant_from_header(self):
        """Test getting tenant from header."""
        provider = LogtoAuthProvider(
            endpoint="https://test.logto.app", app_id="test-app-id"
        )

        # Mock request with tenant header
        class MockRequest:
            headers = {"X-Tenant-ID": "tenant-789"}

        tenant = await provider.get_current_tenant(MockRequest())

        assert tenant is not None
        assert tenant.id == "tenant-789"
        assert tenant.name == "Tenant tenant-789"
        assert tenant.is_active is True
