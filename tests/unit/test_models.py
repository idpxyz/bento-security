"""Unit tests for security models."""

import pytest

from bento_security import (
    CurrentTenant,
    CurrentUser,
    PermissionDeniedError,
    SecurityError,
    TenantAccessDeniedError,
    UnauthorizedError,
)


@pytest.mark.unit
class TestCurrentUser:
    """Test CurrentUser model."""

    def test_create_user_with_all_fields(self):
        """Test creating a user with all fields."""
        user = CurrentUser(
            id="123",
            username="testuser",
            email="test@example.com",
            permissions=["read", "write"],
            roles=["admin"],
            tenant_id="tenant-1",
            metadata={"key": "value"},
        )

        assert user.id == "123"
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.permissions == ["read", "write"]
        assert user.roles == ["admin"]
        assert user.tenant_id == "tenant-1"
        assert user.metadata == {"key": "value"}

    def test_create_user_with_minimal_fields(self):
        """Test creating a user with only required fields."""
        user = CurrentUser(id="123", username="testuser")

        assert user.id == "123"
        assert user.username == "testuser"
        assert user.email is None
        assert user.permissions == []  # Auto-initialized by __post_init__
        assert user.roles == []  # Auto-initialized by __post_init__
        assert user.tenant_id is None
        assert user.metadata == {}  # Auto-initialized by __post_init__

    def test_post_init_converts_none_to_empty_list(self):
        """Test __post_init__ converts None to empty containers."""
        user = CurrentUser(
            id="123",
            username="testuser",
            permissions=None,
            roles=None,
            metadata=None,
        )

        assert user.permissions == []
        assert user.roles == []
        assert user.metadata == {}

    def test_has_permission_true(self):
        """Test has_permission() returns True when user has permission."""
        user = CurrentUser(id="123", username="testuser", permissions=["read", "write"])

        assert user.has_permission("read") is True
        assert user.has_permission("write") is True

    def test_has_permission_false(self):
        """Test has_permission() returns False when user lacks permission."""
        user = CurrentUser(id="123", username="testuser", permissions=["read"])

        assert user.has_permission("write") is False

    def test_has_permission_with_none_permissions(self):
        """Test has_permission() handles None permissions gracefully."""
        user = CurrentUser(id="123", username="testuser")
        user.permissions = None  # Simulate edge case

        assert user.has_permission("read") is False

    def test_has_role_true(self):
        """Test has_role() returns True when user has role."""
        user = CurrentUser(id="123", username="testuser", roles=["admin", "user"])

        assert user.has_role("admin") is True
        assert user.has_role("user") is True

    def test_has_role_false(self):
        """Test has_role() returns False when user lacks role."""
        user = CurrentUser(id="123", username="testuser", roles=["user"])

        assert user.has_role("admin") is False

    def test_has_role_with_none_roles(self):
        """Test has_role() handles None roles gracefully."""
        user = CurrentUser(id="123", username="testuser")
        user.roles = None  # Simulate edge case

        assert user.has_role("admin") is False

    def test_has_any_permission_true(self):
        """Test has_any_permission() returns True when user has any."""
        user = CurrentUser(id="123", username="testuser", permissions=["read", "write"])

        assert user.has_any_permission(["read", "delete"]) is True
        assert user.has_any_permission(["write", "execute"]) is True

    def test_has_any_permission_false(self):
        """Test has_any_permission() returns False when user has none."""
        user = CurrentUser(id="123", username="testuser", permissions=["read"])

        assert user.has_any_permission(["write", "delete"]) is False

    def test_has_any_permission_with_none_permissions(self):
        """Test has_any_permission() handles None permissions gracefully."""
        user = CurrentUser(id="123", username="testuser")
        user.permissions = None

        assert user.has_any_permission(["read", "write"]) is False

    def test_has_all_permissions_true(self):
        """Test has_all_permissions() returns True when user has all."""
        user = CurrentUser(id="123", username="testuser", permissions=["read", "write", "delete"])

        assert user.has_all_permissions(["read", "write"]) is True

    def test_has_all_permissions_false(self):
        """Test has_all_permissions() returns False when missing any."""
        user = CurrentUser(id="123", username="testuser", permissions=["read"])

        assert user.has_all_permissions(["read", "write"]) is False

    def test_has_all_permissions_with_none_permissions(self):
        """Test has_all_permissions() handles None permissions gracefully."""
        user = CurrentUser(id="123", username="testuser")
        user.permissions = None

        assert user.has_all_permissions(["read"]) is False


@pytest.mark.unit
class TestCurrentTenant:
    """Test CurrentTenant model."""

    def test_create_tenant_with_all_fields(self):
        """Test creating a tenant with all fields."""
        tenant = CurrentTenant(
            id="tenant-1",
            name="Test Tenant",
            is_active=True,
            metadata={"plan": "enterprise"},
        )

        assert tenant.id == "tenant-1"
        assert tenant.name == "Test Tenant"
        assert tenant.is_active is True
        assert tenant.metadata == {"plan": "enterprise"}

    def test_create_tenant_with_minimal_fields(self):
        """Test creating a tenant with only required fields."""
        tenant = CurrentTenant(id="tenant-1", name="Test Tenant")

        assert tenant.id == "tenant-1"
        assert tenant.name == "Test Tenant"
        assert tenant.is_active is True  # Default value
        assert tenant.metadata == {}  # Auto-initialized

    def test_post_init_converts_none_metadata(self):
        """Test __post_init__ converts None metadata to empty dict."""
        tenant = CurrentTenant(id="tenant-1", name="Test Tenant", metadata=None)

        assert tenant.metadata == {}


@pytest.mark.unit
class TestSecurityExceptions:
    """Test security exception classes."""

    def test_security_error_base_class(self):
        """Test SecurityError base exception."""
        error = SecurityError("Test error")

        assert str(error) == "Test error"
        assert isinstance(error, Exception)

    def test_unauthorized_error_default_message(self):
        """Test UnauthorizedError with default message."""
        error = UnauthorizedError()

        assert str(error) == "Authentication required"
        assert isinstance(error, SecurityError)

    def test_unauthorized_error_custom_message(self):
        """Test UnauthorizedError with custom message."""
        error = UnauthorizedError("Please log in")

        assert str(error) == "Please log in"

    def test_permission_denied_error_without_permission(self):
        """Test PermissionDeniedError without specific permission."""
        error = PermissionDeniedError()

        assert str(error) == "Permission denied"
        assert error.permission is None
        assert isinstance(error, SecurityError)

    def test_permission_denied_error_with_permission(self):
        """Test PermissionDeniedError with specific permission."""
        error = PermissionDeniedError(permission="admin")

        assert str(error) == "Permission denied: admin"
        assert error.permission == "admin"

    def test_tenant_access_denied_error(self):
        """Test TenantAccessDeniedError."""
        error = TenantAccessDeniedError(tenant_id="tenant-123")

        assert str(error) == "Access denied to tenant: tenant-123"
        assert error.tenant_id == "tenant-123"
        assert isinstance(error, SecurityError)
