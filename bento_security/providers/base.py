"""Base authentication provider interface."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from ..core.models import CurrentTenant, CurrentUser

if TYPE_CHECKING:
    from ..core.abstractions import RequestLike


class AuthProvider(ABC):
    """Abstract base class for authentication providers.

    This interface defines the contract that all authentication providers
    must implement to integrate with bento-security.
    """

    @abstractmethod
    async def get_current_user(self, request: RequestLike) -> CurrentUser | None:
        """Extract and validate user information from the request.

        Args:
            request: The incoming HTTP request

        Returns:
            Current user information if authenticated, None otherwise

        Raises:
            AuthenticationError: If token is invalid or malformed
        """
        pass

    @abstractmethod
    async def get_current_tenant(self, request: RequestLike) -> CurrentTenant | None:
        """Extract tenant information from the request.

        Args:
            request: The incoming HTTP request

        Returns:
            Current tenant information if available, None otherwise
        """
        pass

    async def get_user_permissions(self, user_id: str) -> list[str]:
        """Get permissions for a specific user.

        This is an optional method that providers can override
        if they support dynamic permission fetching.

        Args:
            user_id: The user identifier

        Returns:
            List of permissions for the user
        """
        return []

    async def refresh_user_permissions(self, user_id: str) -> list[str]:
        """Refresh and return updated permissions for a user.
        This is useful for invalidating cached permissions.
        Args:
            user_id: The user identifier
        Returns:
            Updated list of permissions for the user
        """
        return []

    # =========== M2M Authentication Support ===========

    def supports_m2m(self) -> bool:
        """Check if this provider supports M2M (Machine-to-Machine) authentication.

        Returns:
            True if M2M authentication is supported, False otherwise
        """
        return False

    def should_use_m2m_auth(self, request: RequestLike) -> bool:
        """Determine if M2M authentication should be used for this request.

        This method checks various request indicators to determine if the
        request should be authenticated using M2M credentials.

        Args:
            request: The incoming HTTP request

        Returns:
            True if M2M authentication should be used, False otherwise
        """
        return False

    async def authenticate_m2m(self, request: RequestLike) -> CurrentUser | None:
        """Authenticate using M2M (Machine-to-Machine) credentials.

        This method performs the full M2M authentication flow:
        1. Extract M2M credentials from request
        2. Obtain M2M access token
        3. Verify the token
        4. Create and return a machine user

        Args:
            request: The incoming HTTP request

        Returns:
            Machine user if M2M authentication succeeds, None otherwise
        """
        return None

    # M2M authentication methods (optional, implemented by providers that support M2M)
    # Providers can inherit from M2MAuthMixin to get these for free
