"""认证提供器配置 - 这是唯一知道具体认证平台的地方."""

from typing import cast

from bento_security.providers.auth0 import Auth0AuthProvider
from bento_security.providers.base import AuthProvider
from bento_security.providers.logto import LogtoAuthProvider

from .settings import settings


def create_auth_provider() -> AuthProvider:
    """根据配置创建认证提供器.

    这是唯一需要知道具体认证平台的函数。
    业务代码通过依赖注入获取 AuthProvider，不需要知道具体类型。

    Returns:
        配置好的认证提供器实例

    Raises:
        ValueError: 如果配置了不支持的认证平台
    """
    platform = settings.auth_platform.lower()

    if platform == "logto":
        if not all([settings.logto_endpoint, settings.logto_app_id]):
            raise ValueError("Logto configuration is incomplete")

        return LogtoAuthProvider(
            endpoint=cast(str, settings.logto_endpoint),
            app_id=cast(str, settings.logto_app_id),
            app_secret=settings.logto_app_secret,  # M2M 支持（可选）
            resource_indicator=settings.logto_resource,
        )

    elif platform == "auth0":
        if not all([settings.auth0_domain, settings.auth0_client_id]):
            raise ValueError("Auth0 configuration is incomplete")

        return Auth0AuthProvider(
            domain=cast(str, settings.auth0_domain),
            client_id=cast(str, settings.auth0_client_id),
            client_secret=settings.auth0_client_secret,  # M2M 支持（可选）
            audience=settings.auth0_audience,
        )

    else:
        supported_platforms = "logto, auth0"
        raise ValueError(f"Unsupported auth platform: {platform}. Supported: {supported_platforms}")
