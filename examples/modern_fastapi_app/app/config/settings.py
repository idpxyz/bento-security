"""应用配置 - 环境变量管理."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用设置（从环境变量加载）."""

    # 应用基础配置
    app_name: str = "Modern FastAPI App"
    debug: bool = False
    disable_auth: bool = False  # 设置为 True 可临时禁用认证（仅开发环境）

    # 认证平台选择
    auth_platform: str = "logto"  # logto, auth0, keycloak

    # Logto 配置
    logto_endpoint: str | None = None
    logto_app_id: str | None = None
    logto_app_secret: str | None = None
    logto_resource: str | None = None

    # Auth0 配置
    auth0_domain: str | None = None
    auth0_client_id: str | None = None
    auth0_client_secret: str | None = None
    auth0_audience: str | None = None

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "allow"  # 允许额外的环境变量（为了向后兼容）


# 全局配置实例
settings = Settings()
