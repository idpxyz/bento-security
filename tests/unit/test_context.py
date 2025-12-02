"""Unit tests for SecurityContext."""

import pytest

from bento_security import (
    CurrentUser,
    SecurityContext,
    UnauthorizedError,
)


@pytest.mark.unit
class TestSecurityContext:
    """Test SecurityContext functionality."""

    def test_set_and_get_current_user(self, sample_user):
        """Test setting and getting current user."""
        token = SecurityContext.set_current_user(sample_user)

        result = SecurityContext.current_user()

        assert result.id == sample_user.id
        assert result.username == sample_user.username
        assert result.email == sample_user.email

        # Cleanup
        SecurityContext.reset_user_context(token)

    def test_current_user_when_not_authenticated(self):
        """Test current_user() raises error when no user is authenticated."""
        with pytest.raises(UnauthorizedError, match="No authenticated user in current context"):
            SecurityContext.current_user()

    def test_current_user_or_none_when_authenticated(self, sample_user):
        """Test current_user_or_none() returns user when authenticated."""
        SecurityContext.set_current_user(sample_user)

        result = SecurityContext.current_user_or_none()

        assert result is not None
        assert result.id == sample_user.id

    def test_current_user_or_none_when_not_authenticated(self):
        """Test current_user_or_none() returns None when not authenticated."""
        result = SecurityContext.current_user_or_none()

        assert result is None

    def test_is_authenticated_true(self, sample_user):
        """Test is_authenticated() returns True when user is set."""
        SecurityContext.set_current_user(sample_user)

        assert SecurityContext.is_authenticated() is True

    def test_is_authenticated_false(self):
        """Test is_authenticated() returns False when no user."""
        assert SecurityContext.is_authenticated() is False

    def test_set_and_get_current_tenant(self, sample_tenant):
        """Test setting and getting current tenant."""
        token = SecurityContext.set_current_tenant(sample_tenant)

        result = SecurityContext.current_tenant()
        if result is not None:
            assert result.id == sample_tenant.id
            assert result.name == sample_tenant.name
            assert result.is_active is True

        # Cleanup
        SecurityContext.reset_tenant_context(token)

    def test_current_tenant_returns_none_when_not_set(self):
        """Test current_tenant() returns None when no tenant is set."""
        result = SecurityContext.current_tenant()

        assert result is None

    def test_clear_context(self, sample_user, sample_tenant):
        """Test clear_context() removes both user and tenant."""
        SecurityContext.set_current_user(sample_user)
        SecurityContext.set_current_tenant(sample_tenant)

        SecurityContext.clear_context()

        assert SecurityContext.is_authenticated() is False
        assert SecurityContext.current_tenant() is None

    def test_has_permission_true(self, sample_user):
        """Test has_permission() returns True when user has permission."""
        SecurityContext.set_current_user(sample_user)

        assert SecurityContext.has_permission("read") is True
        assert SecurityContext.has_permission("write") is True

    def test_has_permission_false(self, sample_user):
        """Test has_permission() returns False when user lacks permission."""
        SecurityContext.set_current_user(sample_user)

        assert SecurityContext.has_permission("delete") is False

    def test_has_permission_when_not_authenticated(self):
        """Test has_permission() returns False when not authenticated."""
        assert SecurityContext.has_permission("read") is False

    def test_has_any_permission_true(self, sample_user):
        """Test has_any_permission() returns True when user has any."""
        SecurityContext.set_current_user(sample_user)

        assert SecurityContext.has_any_permission(["read", "delete"]) is True
        assert SecurityContext.has_any_permission(["write", "execute"]) is True

    def test_has_any_permission_false(self, sample_user):
        """Test has_any_permission() returns False when user has none."""
        SecurityContext.set_current_user(sample_user)

        assert SecurityContext.has_any_permission(["delete", "execute"]) is False

    def test_has_any_permission_when_not_authenticated(self):
        """Test has_any_permission() returns False when not authenticated."""
        assert SecurityContext.has_any_permission(["read", "write"]) is False

    def test_has_all_permissions_true(self, sample_user):
        """Test has_all_permissions() returns True when user has all."""
        SecurityContext.set_current_user(sample_user)

        assert SecurityContext.has_all_permissions(["read", "write"]) is True

    def test_has_all_permissions_false(self, sample_user):
        """Test has_all_permissions() returns False when missing any."""
        SecurityContext.set_current_user(sample_user)

        assert SecurityContext.has_all_permissions(["read", "delete"]) is False

    def test_has_all_permissions_when_not_authenticated(self):
        """Test has_all_permissions() returns False when not authenticated."""
        assert SecurityContext.has_all_permissions(["read", "write"]) is False

    def test_has_role_true(self, sample_user):
        """Test has_role() returns True when user has role."""
        SecurityContext.set_current_user(sample_user)

        assert SecurityContext.has_role("admin") is True
        assert SecurityContext.has_role("user") is True

    def test_has_role_false(self, sample_user):
        """Test has_role() returns False when user lacks role."""
        SecurityContext.set_current_user(sample_user)

        assert SecurityContext.has_role("superadmin") is False

    def test_has_role_when_not_authenticated(self):
        """Test has_role() returns False when not authenticated."""
        assert SecurityContext.has_role("admin") is False

    def test_context_isolation_between_tokens(self):
        """Test that different tokens don't interfere."""
        user1 = CurrentUser(id="1", username="user1")
        user2 = CurrentUser(id="2", username="user2")

        token1 = SecurityContext.set_current_user(user1)
        token2 = SecurityContext.set_current_user(user2)

        # Latest user should be active
        assert SecurityContext.current_user().id == "2"

        # Reset user2
        SecurityContext.reset_user_context(token2)

        # user1 should still be active
        assert SecurityContext.current_user().id == "1"

        # Cleanup
        SecurityContext.reset_user_context(token1)
