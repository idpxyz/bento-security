"""M2M (Machine-to-Machine) authentication support."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING, Any

import httpx
import jwt
from jwt import PyJWKClient

if TYPE_CHECKING:
    from fastapi import Request

from ..core.models import CurrentUser


@dataclass
class M2MConfig:
    """Configuration for M2M (Machine-to-Machine) authentication.

    This class contains all the necessary parameters to configure
    OAuth 2.0 Client Credentials flow for M2M authentication.
    """

    token_endpoint: str
    """OAuth 2.0 token endpoint URL"""

    jwks_endpoint: str
    """JWKS (JSON Web Key Set) endpoint URL for token verification"""

    client_id: str
    """OAuth 2.0 client identifier"""

    client_secret: str
    """OAuth 2.0 client secret"""

    resource: str | None = None
    """Resource indicator (audience) for the access token"""

    issuer: str | None = None
    """Expected token issuer for verification"""

    grant_type: str = "client_credentials"
    """OAuth 2.0 grant type (default: client_credentials)"""

    scope: str = "openid profile"
    """OAuth 2.0 scopes to request"""


class M2MAuthMixin:
    """Mixin class providing M2M authentication capabilities.

    This mixin can be used by any authentication provider to add
    M2M (Machine-to-Machine) authentication support using OAuth 2.0
    Client Credentials flow.

    Usage:
        class MyAuthProvider(AuthProvider, M2MAuthMixin):
            def __init__(self, ...):
                # Initialize M2M config
                m2m_config = M2MConfig(...)
                M2MAuthMixin.__init__(self, m2m_config)
    """

    def __init__(self, m2m_config: M2MConfig | None = None):
        """Initialize M2M authentication support.

        Args:
            m2m_config: M2M configuration, None to disable M2M support
        """
        self.m2m_config = m2m_config
        self._jwks_client: PyJWKClient | None = None
        self._jwks_cache_time: datetime | None = None

        if m2m_config and m2m_config.jwks_endpoint:
            self._jwks_client = PyJWKClient(
                m2m_config.jwks_endpoint,
                cache_keys=True,
                max_cached_keys=16,
            )

    # =========== AuthProvider M2M Interface Implementation ===========

    def supports_m2m(self) -> bool:
        """Check if M2M authentication is supported."""
        return self.m2m_config is not None

    def should_use_m2m_auth(self, request: Request) -> bool:
        """Determine if M2M authentication should be used for this request."""
        if not self.supports_m2m():
            return False

        # Check for explicit M2M flag
        m2m_flag = request.headers.get("X-M2M-Auth", "").lower()
        if m2m_flag == "true":
            return True

        # Check for client credentials in headers
        client_id = request.headers.get("X-Client-ID")
        client_secret = request.headers.get("X-Client-Secret")
        if client_id and client_secret:
            return (
                client_id == self.m2m_config.client_id
                and client_secret == self.m2m_config.client_secret
            )

        return False

    async def authenticate_m2m(self, request: Request) -> CurrentUser | None:
        """Perform M2M authentication."""
        if not self.supports_m2m():
            return None

        try:
            # 1. Get M2M access token
            access_token = await self.get_m2m_access_token()
            if not access_token:
                return None

            # 2. Verify the token
            token_info = await self.verify_m2m_token(access_token)
            if not token_info:
                return None

            # 3. Create machine user
            return self.create_m2m_user(token_info, request)

        except Exception:
            return None

    # =========== M2M Implementation Methods ===========

    async def get_m2m_access_token(self) -> str | None:
        """Get M2M access token using OAuth 2.0 Client Credentials grant.

        This method implements the standard OAuth 2.0 Client Credentials
        flow to obtain an access token for machine-to-machine communication.

        Returns:
            Access token string if successful, None otherwise
        """
        if not self.m2m_config:
            return None

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.m2m_config.token_endpoint,
                    data={
                        "grant_type": self.m2m_config.grant_type,
                        "client_id": self.m2m_config.client_id,
                        "client_secret": self.m2m_config.client_secret,
                        "resource": self.m2m_config.resource,
                        "scope": self.m2m_config.scope,
                    },
                )

                if response.status_code == 200:
                    token_data = response.json()
                    return token_data.get("access_token")
        except Exception:
            pass

        return None

    async def verify_m2m_token(self, token: str) -> dict[str, Any] | None:
        """Verify M2M JWT token using JWKS.

        This method verifies the JWT token signature, expiration,
        and other claims using the configured JWKS endpoint.

        Args:
            token: JWT token to verify

        Returns:
            Decoded token payload if valid, None otherwise
        """
        if not self.m2m_config or not self._jwks_client:
            return None

        try:
            # Get signing key from JWKS
            signing_key = self._jwks_client.get_signing_key_from_jwt(token)

            # Verify and decode token
            decoded_token = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256", "ES256"],
                audience=self.m2m_config.client_id,
                issuer=self.m2m_config.issuer,
                options={
                    "verify_signature": True,
                    "verify_exp": True,
                    "verify_aud": True,
                    "verify_iss": True if self.m2m_config.issuer else False,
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

    def create_m2m_user(self, token_info: dict[str, Any], request: Request) -> CurrentUser:
        """Create a machine user from M2M token information.

        This method creates a CurrentUser object representing a machine/service
        based on the information extracted from the M2M access token.

        Args:
            token_info: Decoded M2M token payload
            request: HTTP request (for extracting tenant info, etc.)

        Returns:
            CurrentUser object representing the machine
        """
        return CurrentUser(
            id=f"m2m:{self.m2m_config.client_id}",
            username=f"machine-{self.m2m_config.client_id}",
            email=None,  # Machines don't have email
            permissions=token_info.get("permissions", []),
            roles=["machine"] + token_info.get("roles", []),
            tenant_id=request.headers.get("X-Tenant-ID"),
            metadata={
                "type": "machine",
                "client_id": self.m2m_config.client_id,
                "token_type": "client_credentials",
                "auth_method": "m2m",
                "sub": token_info.get("sub"),
                "iss": token_info.get("iss"),
                "aud": token_info.get("aud"),
            },
        )

    # =========== Helper Methods ===========

    def _extract_scopes_as_permissions(self, token_info: dict[str, Any]) -> list[str]:
        """Extract permissions from token scopes.

        Different OAuth providers store permissions in different ways.
        This method provides a common way to extract them.

        Args:
            token_info: Decoded token payload

        Returns:
            List of permissions/scopes
        """
        # Try different common scope/permission fields
        scopes = token_info.get("scope", "")
        if isinstance(scopes, str):
            scopes = scopes.split()

        permissions = token_info.get("permissions", [])
        if isinstance(permissions, str):
            permissions = permissions.split()

        # Combine scopes and explicit permissions
        all_permissions = list(set(scopes + permissions))

        # Filter out standard OAuth scopes that aren't really permissions
        oauth_scopes = {"openid", "profile", "email", "offline_access"}
        return [p for p in all_permissions if p not in oauth_scopes]

    def _extract_roles(self, token_info: dict[str, Any]) -> list[str]:
        """Extract roles from token information.

        Args:
            token_info: Decoded token payload

        Returns:
            List of roles
        """
        roles = token_info.get("roles", [])
        if isinstance(roles, str):
            roles = [roles]

        # Add default machine role
        if "machine" not in roles:
            roles.append("machine")

        return roles
