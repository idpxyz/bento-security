"""应用依赖 - 统一管理所有 FastAPI 依赖."""

from functools import lru_cache
from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.config.auth import create_auth_provider
from app.config.settings import settings
from bento_security import CurrentUser
from bento_security.integrations.fastapi import get_current_user_dependency
from bento_security.providers.base import AuthProvider

# ============================================================
# 基础服务依赖
# ============================================================


@lru_cache
def get_auth_provider() -> AuthProvider:
    """获取认证提供器实例（单例）."""
    return create_auth_provider()


# ============================================================
# 用户认证依赖
# ============================================================


def get_current_user() -> CurrentUser:
    """获取当前认证用户.

    ✅ 科学的方式：使用 bento-security 提供的依赖
    - 自动从 SecurityContext 获取用户
    - 不需要手动适配 Request
    - 中间件已经处理了所有认证逻辑

    Returns:
        当前认证的用户对象

    Raises:
        HTTPException: 如果认证失败（401）
    """
    # 🔧 检查是否禁用认证（仅开发环境）
    if settings.disable_auth:
        # 使用统一的权限定义
        from bento_security import ProductPermissions

        return CurrentUser(
            id="test-user",
            username="test-user",
            email="test@example.com",
            permissions=[
                ProductPermissions.READ,
                ProductPermissions.CREATE,
                ProductPermissions.UPDATE,
                ProductPermissions.DELETE,
            ],
            roles=["admin"],
            metadata={"auth_disabled": True, "environment": "development"},
        )

    # ✅ 使用 bento-security 的依赖（科学方式）
    bento_dependency = get_current_user_dependency()
    user = bento_dependency()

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
