"""API 层依赖 - 提供路由所需的依赖."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status

from app.config.settings import settings
from app.core.dependencies import get_auth_provider
from bento_security import CurrentUser
from bento_security.providers.base import AuthProvider


async def get_current_user(
    request: Request,
    auth_provider: Annotated[AuthProvider, Depends(get_auth_provider)],
) -> CurrentUser:
    """获取当前认证用户.

    这个依赖：
    1. 检查是否禁用认证（开发模式）
    2. 如果禁用，返回测试用户
    3. 否则从请求中提取认证信息并验证

    Args:
        request: FastAPI 请求对象
        auth_provider: 认证提供器（通过依赖注入）

    Returns:
        当前认证的用户对象

    Raises:
        HTTPException: 如果认证失败（401）
    """
    # 🔧 检查是否禁用认证（仅开发环境）
    if settings.disable_auth:
        # 返回测试用户，具有所有权限
        return CurrentUser(
            id="test-user",
            username="test-user",
            email="test@example.com",
            permissions=["product:read", "product:create", "product:update", "product:delete"],
            roles=["admin"],
            metadata={"auth_disabled": True, "environment": "development"},
        )

    # 正常认证流程
    user = await auth_provider.get_current_user(request)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


def require_permission(permission: str):
    """创建一个需要特定权限的依赖.

    这是一个依赖工厂，用于创建权限检查依赖。

    Args:
        permission: 需要的权限（如 "product:create"）

    Returns:
        检查权限的依赖函数

    Example:
        @router.post("/products")
        async def create_product(
            _: Annotated[None, Depends(require_permission("product:create"))]
        ):
            # 只有有权限的用户能访问
            ...
    """

    async def permission_checker(
        current_user: Annotated[CurrentUser, Depends(get_current_user)],
    ) -> None:
        if not current_user.has_permission(permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {permission} required",
            )

    return permission_checker


def require_role(role: str):
    """创建一个需要特定角色的依赖.

    Args:
        role: 需要的角色（如 "admin"）

    Returns:
        检查角色的依赖函数

    Example:
        @router.delete("/products/{id}")
        async def delete_product(
            _: Annotated[None, Depends(require_role("admin"))]
        ):
            # 只有管理员能访问
            ...
    """

    async def role_checker(current_user: Annotated[CurrentUser, Depends(get_current_user)]) -> None:
        if not current_user.has_role(role):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role required: {role}",
            )

    return role_checker
