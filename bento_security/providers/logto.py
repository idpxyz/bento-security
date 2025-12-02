"""Logto authentication provider."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

import httpx
import jwt
from jwt import PyJWKClient

from ..core.models import CurrentTenant, CurrentUser
from .base import AuthProvider
from .m2m import M2MAuthMixin, M2MConfig

if TYPE_CHECKING:
    from fastapi import Request


def extract_bearer_token(request: Request) -> str | None:
    """Extract Bearer token from Authorization header."""
    # HTTP headers are case-insensitive, try both cases
    authorization = request.headers.get("Authorization") or request.headers.get("authorization")
    if not authorization:
        return None

    if not authorization.startswith("Bearer "):
        return None

    return authorization[7:]  # Remove "Bearer " prefix


class LogtoAuthProvider(AuthProvider, M2MAuthMixin):
    """Authentication provider for Logto.

    This provider integrates with Logto authentication service
    to validate JWT tokens and extract user information.
    Supports both user authentication and M2M (Machine-to-Machine) authentication.
    """

    def __init__(
        self,
        endpoint: str,
        app_id: str,
        app_secret: str | None = None,
        resource_indicator: str | None = None,
        jwks_cache_ttl: int = 3600,
    ):
        """Initialize Logto authentication provider.

        Args:
            endpoint: Logto server endpoint (e.g., https://your-app.logto.app)
            app_id: Application ID from Logto
            app_secret: Application secret (for machine-to-machine)
            resource_indicator: Resource indicator for API access
            jwks_cache_ttl: JWKS cache TTL in seconds (default: 3600)
        """
        self.endpoint = endpoint.rstrip("/")
        self.app_id = app_id
        self.app_secret = app_secret
        self.resource_indicator = resource_indicator
        self.jwks_cache_ttl = jwks_cache_ttl

        # JWKS client for JWT verification (for user tokens)
        self.jwks_url = f"{self.endpoint}/oidc/jwks"
        self._jwks_client: PyJWKClient | None = None
        self._jwks_cache_time: datetime | None = None

        # Initialize M2M authentication support
        m2m_config = None
        if app_secret:
            m2m_config = M2MConfig(
                token_endpoint=f"{self.endpoint}/oidc/token",
                jwks_endpoint=f"{self.endpoint}/oidc/jwks",
                client_id=app_id,
                client_secret=app_secret,
                resource=resource_indicator or f"{self.endpoint}/api",
                issuer=f"{self.endpoint}/oidc",
                scope="openid profile",
            )

        # Initialize M2M mixin
        M2MAuthMixin.__init__(self, m2m_config)

    # Override AuthProvider M2M methods to use mixin implementations
    def supports_m2m(self) -> bool:
        """Override to use M2M mixin implementation."""
        return M2MAuthMixin.supports_m2m(self)

    def should_use_m2m_auth(self, request: Request) -> bool:
        """Override to use M2M mixin implementation."""
        return M2MAuthMixin.should_use_m2m_auth(self, request)

    async def authenticate_m2m(self, request: Request) -> CurrentUser | None:
        """Override to use M2M mixin implementation."""
        return await M2MAuthMixin.authenticate_m2m(self, request)

    async def get_current_user(self, request: Request) -> CurrentUser | None:
        """Extract user from Logto JWT token or M2M context."""
        # 1. Try user Bearer token first (user authentication)
        token = extract_bearer_token(request)
        if token:
            try:
                user_info = await self._verify_user_token(token)
                if user_info:
                    return self._create_user_from_token(user_info, request)
            except Exception:
                pass  # Continue to M2M check

        # 2. Try M2M authentication (using mixin implementation)
        if self.should_use_m2m_auth(request):
            return await self.authenticate_m2m(request)

        return None

    async def get_current_tenant(self, request: Request) -> CurrentTenant | None:
        """Extract tenant information from Logto token or headers."""
        # Try to get tenant from custom header first
        tenant_id = request.headers.get("X-Tenant-ID")
        if tenant_id:
            return CurrentTenant(id=tenant_id, name=f"Tenant {tenant_id}", is_active=True)

        # Try to get tenant from user token
        user = await self.get_current_user(request)
        if user and user.tenant_id:
            return CurrentTenant(id=user.tenant_id, name=f"Tenant {user.tenant_id}", is_active=True)

        return None

    async def get_user_permissions(self, user_id: str) -> list[str]:
        """Get permissions for a user from Logto."""
        try:
            # Note: In a real implementation, you would call Logto's Management API
            permissions = await self._fetch_user_permissions(user_id)
            return permissions
        except Exception:
            return []

    def _get_jwks_client(self) -> PyJWKClient:
        """Get or create JWKS client with caching."""
        now = datetime.now()

        # Refresh cache if needed
        if (
            self._jwks_client is None
            or self._jwks_cache_time is None
            or (now - self._jwks_cache_time).total_seconds() > self.jwks_cache_ttl
        ):
            self._jwks_client = PyJWKClient(
                self.jwks_url,
                cache_keys=True,
                max_cached_keys=16,
            )
            self._jwks_cache_time = now

        return self._jwks_client

    async def _verify_user_token(self, token: str) -> dict | None:
        """Verify user JWT token with Logto and return user information.

        This method:
        1. Fetches JWKS (public keys) from Logto
        2. Verifies JWT signature using public key
        3. Validates token expiration and issuer
        4. Returns decoded token payload
        """
        try:
            # Get JWKS client
            jwks_client = self._get_jwks_client()

            # Get signing key from JWKS
            signing_key = jwks_client.get_signing_key_from_jwt(token)

            # Verify and decode token
            decoded_token = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256", "ES256", "ES384"],  # 添加 ES384 支持
                audience=self.resource_indicator or self.app_id,  # 使用正确的 audience
                issuer=f"{self.endpoint}/oidc",
                options={
                    "verify_signature": True,
                    "verify_exp": True,
                    "verify_aud": True,
                    "verify_iss": True,
                },
            )

            return decoded_token
        except jwt.ExpiredSignatureError:
            # Token has expired
            return None
        except jwt.InvalidTokenError:
            # Invalid token (signature, format, etc.)
            return None
        except Exception:
            # Other errors (network, JWKS fetch, etc.)
            return None

    def _create_user_from_token(self, token_info: dict, request: Request) -> CurrentUser:
        """Create CurrentUser from verified token information.

        Args:
            token_info: Decoded JWT token payload
            request: HTTP request for extracting additional context

        Returns:
            CurrentUser object representing the authenticated user
        """
        return CurrentUser(
            id=token_info.get("sub", ""),
            username=token_info.get("username", ""),
            email=token_info.get("email"),
            permissions=token_info.get("permissions", []),
            roles=token_info.get("roles", []),
            tenant_id=token_info.get("tenant_id") or request.headers.get("X-Tenant-ID"),
            metadata={
                "logto_user_id": token_info.get("sub"),
                "token_type": "access_token",
                "iss": token_info.get("iss"),
                "aud": token_info.get("aud"),
            },
        )

    async def _fetch_user_permissions(self, user_id: str) -> list[str]:
        """Fetch user permissions from Logto Management API.

        Note: This requires Management API access token.
        """
        if not self.app_secret:
            # Cannot fetch permissions without app secret
            return []

        try:
            # Get Management API access token
            access_token = await self._get_management_token()
            if not access_token:
                return []

            # Fetch user roles and permissions
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.endpoint}/api/users/{user_id}/roles",
                    headers={"Authorization": f"Bearer {access_token}"},
                )

                if response.status_code == 200:
                    roles_data = response.json()
                    # Extract permissions from roles
                    permissions = []
                    for role in roles_data:
                        permissions.extend(role.get("scopes", []))
                    return list(set(permissions))  # Remove duplicates

            return []
        except Exception:
            return []

    # Note: M2M authentication methods are now provided by M2MAuthMixin

    async def _get_management_token(self) -> str | None:
        """Get Management API access token using app credentials."""
        if not self.app_secret:
            return None

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.endpoint}/oidc/token",
                    data={
                        "grant_type": "client_credentials",
                        "client_id": self.app_id,
                        "client_secret": self.app_secret,
                        "resource": f"{self.endpoint}/api",
                        "scope": "all",
                    },
                )

                if response.status_code == 200:
                    token_data = response.json()
                    return token_data.get("access_token")

            return None
        except Exception:
            return None
