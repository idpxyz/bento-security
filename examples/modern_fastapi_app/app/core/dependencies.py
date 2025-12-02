"""核心依赖注入 - 提供全局服务."""

from functools import lru_cache

from app.config.auth import create_auth_provider

from bento_security.providers.base import AuthProvider


@lru_cache
def get_auth_provider() -> AuthProvider:
    """获取认证提供器实例（单例）.

    使用 lru_cache 确保只创建一次实例。

    Returns:
        认证提供器实例（抽象接口）
    """
    return create_auth_provider()
