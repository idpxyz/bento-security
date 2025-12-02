"""Auth0 authentication provider."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import jwt
from jwt import PyJWKClient

from ..core.models import CurrentTenant, CurrentUser
from .base import AuthProvider
from .m2m import M2MAuthMixin, M2MConfig

if TYPE_CHECKING:
    from fastapi import Request


def extract_bearer_token(request: Request) -> str | None:
    """Extract Bearer token from Authorization header."""
    authorization = request.headers.get("Authorization")
    if not authorization:
        return None

    if not authorization.startswith("Bearer "):
        return None

    return authorization[7:]  # Remove "Bearer " prefix


class Auth0AuthProvider(AuthProvider, M2MAuthMixin):
    """Authentication provider for Auth0.

    This provider integrates with Auth0 authentication service
    to validate JWT tokens and extract user information.
    Supports both user authentication and M2M (Machine-to-Machine) authentication.
    """

    def __init__(
        self,
        domain: str,
        client_id: str,
        client_secret: str | None = None,
        audience: str | None = None,
    ):
        """Initialize Auth0 authentication provider.

        Args:
            domain: Auth0 domain (e.g., your-tenant.auth0.com)
            client_id: Auth0 application client ID
            client_secret: Auth0 application client secret (for M2M)
            audience: API identifier for token validation
        """
        self.domain = domain.rstrip("/")
        self.client_id = client_id
        self.client_secret = client_secret
        self.audience = audience

        # JWKS client for JWT verification (for user tokens)
        self.jwks_url = f"https://{self.domain}/.well-known/jwks.json"
        self._jwks_client: PyJWKClient | None = None

        # Initialize M2M authentication support
        m2m_config = None
        if client_secret:
            m2m_config = M2MConfig(
                token_endpoint=f"https://{self.domain}/oauth/token",
                jwks_endpoint=f"https://{self.domain}/.well-known/jwks.json",
                client_id=client_id,
                client_secret=client_secret,
                resource=audience,
                issuer=f"https://{self.domain}/",
                scope="openid profile email",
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
        """Extract user from Auth0 JWT token or M2M context."""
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
        """Extract tenant information from Auth0 token or headers."""
        # Auth0 typically uses organizations or custom claims for tenant info
        tenant_id = request.headers.get("X-Tenant-ID")
        if tenant_id:
            return CurrentTenant(id=tenant_id, name=f"Tenant {tenant_id}", is_active=True)

        # Try to extract from token if available
        token = extract_bearer_token(request)
        if token:
            try:
                user_info = await self._verify_user_token(token)
                if user_info and "org_id" in user_info:
                    org_id = user_info["org_id"]
                    return CurrentTenant(
                        id=org_id,
                        name=user_info.get("org_name", f"Organization {org_id}"),
                        is_active=True,
                    )
            except Exception:
                pass

        return None

    async def get_user_permissions(self, user_id: str) -> list[str]:
        """Get permissions for a specific user from Auth0 Management API."""
        # This would require Management API access
        # For now, return empty list
        return []

    def _get_jwks_client(self) -> PyJWKClient:
        """Get or create JWKS client."""
        if self._jwks_client is None:
            self._jwks_client = PyJWKClient(
                self.jwks_url,
                cache_keys=True,
                max_cached_keys=16,
            )
        return self._jwks_client

    async def _verify_user_token(self, token: str) -> dict[str, Any] | None:
        """Verify user JWT token with Auth0 and return user information.

        This method:
        1. Fetches JWKS (public keys) from Auth0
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
                algorithms=["RS256"],
                audience=self.audience or self.client_id,
                issuer=f"https://{self.domain}/",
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

    def _create_user_from_token(self, token_info: dict[str, Any], request: Request) -> CurrentUser:
        """Create CurrentUser from verified token information.

        Args:
            token_info: Decoded JWT token payload
            request: HTTP request for extracting additional context

        Returns:
            CurrentUser object representing the authenticated user
        """
        # Auth0 specific field mapping
        return CurrentUser(
            id=token_info.get("sub", ""),
            username=token_info.get("nickname") or token_info.get("email", ""),
            email=token_info.get("email"),
            permissions=self._extract_permissions(token_info),
            roles=self._extract_roles(token_info),
            tenant_id=token_info.get("org_id") or request.headers.get("X-Tenant-ID"),
            metadata={
                "auth0_user_id": token_info.get("sub"),
                "token_type": "access_token",
                "iss": token_info.get("iss"),
                "aud": token_info.get("aud"),
                "auth_time": token_info.get("auth_time"),
            },
        )

    def _extract_permissions(self, token_info: dict[str, Any]) -> list[str]:
        """Extract permissions from Auth0 token.

        Auth0 typically stores permissions in 'permissions' claim or custom namespace.
        """
        # Standard permissions claim
        permissions = token_info.get("permissions", [])
        if isinstance(permissions, str):
            permissions = permissions.split()

        # Custom namespace permissions (Auth0 pattern)
        namespace_permissions = token_info.get("https://api.example.com/permissions", [])
        if isinstance(namespace_permissions, str):
            namespace_permissions = namespace_permissions.split()

        # Scope-based permissions
        scopes = token_info.get("scope", "")
        if isinstance(scopes, str):
            scopes = scopes.split()

        # Combine all permissions
        all_permissions = list(set(permissions + namespace_permissions + scopes))

        # Filter out standard OAuth scopes
        oauth_scopes = {"openid", "profile", "email", "offline_access"}
        return [p for p in all_permissions if p not in oauth_scopes]

    def _extract_roles(self, token_info: dict[str, Any]) -> list[str]:
        """Extract roles from Auth0 token.

        Auth0 typically stores roles in custom claims.
        """
        # Standard roles claim
        roles = token_info.get("roles", [])
        if isinstance(roles, str):
            roles = [roles]

        # Custom namespace roles (Auth0 pattern)
        namespace_roles = token_info.get("https://api.example.com/roles", [])
        if isinstance(namespace_roles, str):
            namespace_roles = [namespace_roles]

        # App metadata roles
        app_metadata = token_info.get("https://api.example.com/app_metadata", {})
        if isinstance(app_metadata, dict):
            metadata_roles = app_metadata.get("roles", [])
            if isinstance(metadata_roles, str):
                metadata_roles = [metadata_roles]
        else:
            metadata_roles = []

        return list(set(roles + namespace_roles + metadata_roles))
