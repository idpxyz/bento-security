"""Pytest configuration and fixtures for bento-security tests."""

import pytest

from bento_security import CurrentTenant, CurrentUser, SecurityContext


@pytest.fixture(autouse=True)
def clean_security_context():
    """Automatically clean security context before and after each test."""
    SecurityContext.clear_context()
    yield
    SecurityContext.clear_context()


@pytest.fixture
def sample_user() -> CurrentUser:
    """Create a sample user for testing."""
    return CurrentUser(
        id="user-123",
        username="testuser",
        email="test@example.com",
        permissions=["read", "write", "admin"],
        roles=["user", "admin"],
        metadata={"department": "engineering"},
    )


@pytest.fixture
def sample_user_limited() -> CurrentUser:
    """Create a user with limited permissions."""
    return CurrentUser(
        id="user-456",
        username="limiteduser",
        email="limited@example.com",
        permissions=["read"],
        roles=["user"],
    )


@pytest.fixture
def sample_tenant() -> CurrentTenant:
    """Create a sample tenant for testing."""
    return CurrentTenant(
        id="tenant-abc", name="Test Tenant", is_active=True, metadata={"plan": "enterprise"}
    )


@pytest.fixture
def authenticated_context(sample_user, sample_tenant):
    """Set up an authenticated security context."""
    SecurityContext.set_current_user(sample_user)
    SecurityContext.set_current_tenant(sample_tenant)
    yield
    SecurityContext.clear_context()
