"""测试配置和 fixtures."""

import pytest
from fastapi.testclient import TestClient

from bento_security import CurrentUser
from bento_security.providers.base import AuthProvider

from app.main import create_app
from app.core.dependencies import get_auth_provider


class MockAuthProvider(AuthProvider):
    """测试用的 Mock 认证提供器."""

    def __init__(self, user: CurrentUser | None = None):
        self.mock_user = user or CurrentUser(
            id="test-user-id",
            username="test-user",
            email="test@example.com",
            permissions=["product:create", "product:read", "product:delete"],
            roles=["admin"],
        )

    async def get_current_user(self, request):
        return self.mock_user

    async def get_current_tenant(self, request):
        return None

    async def get_user_permissions(self, user_id: str):
        return self.mock_user.permissions if self.mock_user else []


@pytest.fixture
def mock_auth_provider():
    """提供 Mock 认证提供器."""
    return MockAuthProvider()


@pytest.fixture
def client(mock_auth_provider):
    """提供测试客户端（使用 Mock 认证）."""
    app = create_app()

    # 覆盖认证提供器依赖
    app.dependency_overrides[get_auth_provider] = lambda: mock_auth_provider

    with TestClient(app) as test_client:
        yield test_client

    # 清理
    app.dependency_overrides.clear()


@pytest.fixture
def mock_user_without_permissions():
    """提供没有权限的用户."""
    return CurrentUser(
        id="limited-user-id",
        username="limited-user",
        email="limited@example.com",
        permissions=[],  # 没有权限
        roles=["user"],
    )


@pytest.fixture
def client_without_permissions(mock_user_without_permissions):
    """提供没有权限的测试客户端."""
    app = create_app()

    # 使用没有权限的 Mock 用户
    mock_provider = MockAuthProvider(user=mock_user_without_permissions)
    app.dependency_overrides[get_auth_provider] = lambda: mock_provider

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
