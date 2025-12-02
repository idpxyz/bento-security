"""改进后的认证提供器架构示例"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

import httpx
import jwt
from jwt import PyJWKClient


@dataclass
class M2MConfig:
    """M2M 认证配置"""

    token_endpoint: str
    jwks_endpoint: str
    client_id: str
    client_secret: str
    resource: str | None = None
    issuer: str | None = None


class AuthProvider(ABC):
    """改进后的认证提供器基类"""

    @abstractmethod
    async def get_current_user(self, request) -> Optional["CurrentUser"]:
        """获取当前用户（支持用户+M2M认证）"""
        pass

    @abstractmethod
    async def get_current_tenant(self, request) -> Optional["CurrentTenant"]:
        """获取当前租户"""
        pass

    # 新增：M2M 支持查询
    def supports_m2m(self) -> bool:
        """是否支持 M2M 认证"""
        return hasattr(self, "m2m_config") and self.m2m_config is not None

    def should_use_m2m_auth(self, request) -> bool:
        """判断是否使用 M2M 认证（通用逻辑）"""
        if not self.supports_m2m():
            return False

        # 检查 M2M 标志
        if request.headers.get("X-M2M-Auth", "").lower() == "true":
            return True

        # 检查客户端凭证
        client_id = request.headers.get("X-Client-ID")
        client_secret = request.headers.get("X-Client-Secret")
        if client_id and client_secret:
            return (
                client_id == self.m2m_config.client_id
                and client_secret == self.m2m_config.client_secret
            )

        return False


class M2MAuthMixin:
    """M2M 认证混合类 - 提供通用的 M2M 实现"""

    def __init__(self, m2m_config: M2MConfig | None = None):
        self.m2m_config = m2m_config
        self._jwks_client: PyJWKClient | None = None

        if m2m_config:
            self._jwks_client = PyJWKClient(m2m_config.jwks_endpoint)

    async def get_m2m_access_token(self) -> str | None:
        """获取 M2M 访问令牌（OAuth 2.0 Client Credentials）"""
        if not self.m2m_config:
            return None

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.m2m_config.token_endpoint,
                    data={
                        "grant_type": "client_credentials",
                        "client_id": self.m2m_config.client_id,
                        "client_secret": self.m2m_config.client_secret,
                        "resource": self.m2m_config.resource,
                    },
                )

                if response.status_code == 200:
                    return response.json().get("access_token")
        except Exception:
            pass

        return None

    async def verify_m2m_token(self, token: str) -> dict | None:
        """验证 M2M JWT 令牌（通用 JWT 验证）"""
        if not self.m2m_config or not self._jwks_client:
            return None

        try:
            # 获取签名密钥
            signing_key = self._jwks_client.get_signing_key_from_jwt(token)

            # 验证令牌
            decoded_token = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256", "ES256"],
                audience=self.m2m_config.client_id,
                issuer=self.m2m_config.issuer,
                options={
                    "verify_signature": True,
                    "verify_exp": True,
                    "verify_aud": True,
                    "verify_iss": True,
                },
            )

            return decoded_token
        except Exception:
            return None

    def create_m2m_user(self, token_info: dict, request) -> "CurrentUser":
        """创建机器用户（通用逻辑）"""
        from bento_security.models import CurrentUser

        return CurrentUser(
            id=f"m2m:{self.m2m_config.client_id}",
            username=f"machine-{self.m2m_config.client_id}",
            email=None,
            permissions=token_info.get("permissions", []),
            roles=["machine"] + token_info.get("roles", []),
            tenant_id=request.headers.get("X-Tenant-ID"),
            metadata={
                "type": "machine",
                "client_id": self.m2m_config.client_id,
                "token_type": "client_credentials",
                "auth_method": "m2m",
            },
        )

    async def authenticate_m2m(self, request) -> Optional["CurrentUser"]:
        """M2M 认证流程（通用实现）"""
        if not self.supports_m2m():
            return None

        try:
            # 1. 获取 M2M 访问令牌
            access_token = await self.get_m2m_access_token()
            if not access_token:
                return None

            # 2. 验证令牌
            token_info = await self.verify_m2m_token(access_token)
            if not token_info:
                return None

            # 3. 创建机器用户
            return self.create_m2m_user(token_info, request)

        except Exception:
            return None


# ============= 各认证提供器的实现 =============


class LogtoAuthProvider(AuthProvider, M2MAuthMixin):
    """Logto 认证提供器 - 使用通用 M2M 支持"""

    def __init__(
        self,
        endpoint: str,
        app_id: str,
        app_secret: str | None = None,
        resource_indicator: str | None = None,
    ):
        self.endpoint = endpoint.rstrip("/")
        self.app_id = app_id
        self.app_secret = app_secret

        # 初始化 M2M 配置
        m2m_config = None
        if app_secret:
            m2m_config = M2MConfig(
                token_endpoint=f"{self.endpoint}/oidc/token",
                jwks_endpoint=f"{self.endpoint}/oidc/jwks",
                client_id=app_id,
                client_secret=app_secret,
                resource=resource_indicator or f"{self.endpoint}/api",
                issuer=f"{self.endpoint}/oidc",
            )

        # 调用 M2M Mixin 初始化
        M2MAuthMixin.__init__(self, m2m_config)

    async def get_current_user(self, request) -> Optional["CurrentUser"]:
        """统一的用户获取逻辑"""
        # 1. 尝试用户认证
        from bento_security.providers.logto import extract_bearer_token

        token = extract_bearer_token(request)
        if token:
            user_info = await self._verify_user_token(token)
            if user_info:
                return self._create_user_from_token(user_info)

        # 2. 尝试 M2M 认证
        if self.should_use_m2m_auth(request):
            return await self.authenticate_m2m(request)

        return None

    async def get_current_tenant(self, request):
        """租户获取逻辑"""
        # 实现 Logto 特有的租户逻辑
        pass

    async def _verify_user_token(self, token: str) -> dict | None:
        """验证用户 JWT 令牌"""
        # Logto 特有的用户令牌验证逻辑
        pass

    def _create_user_from_token(self, token_info: dict) -> "CurrentUser":
        """从令牌创建用户对象"""
        from bento_security.models import CurrentUser

        return CurrentUser(
            id=token_info.get("sub", ""),
            username=token_info.get("username", ""),
            email=token_info.get("email"),
            permissions=token_info.get("permissions", []),
            roles=token_info.get("roles", []),
            tenant_id=token_info.get("tenant_id"),
            metadata={"token_type": "access_token"},
        )


class Auth0AuthProvider(AuthProvider, M2MAuthMixin):
    """Auth0 认证提供器 - 使用通用 M2M 支持"""

    def __init__(
        self,
        domain: str,
        client_id: str,
        client_secret: str | None = None,
        audience: str | None = None,
    ):
        self.domain = domain
        self.client_id = client_id
        self.client_secret = client_secret
        self.audience = audience

        # 初始化 M2M 配置
        m2m_config = None
        if client_secret:
            m2m_config = M2MConfig(
                token_endpoint=f"https://{domain}/oauth/token",
                jwks_endpoint=f"https://{domain}/.well-known/jwks.json",
                client_id=client_id,
                client_secret=client_secret,
                resource=audience,
                issuer=f"https://{domain}/",
            )

        # 调用 M2M Mixin 初始化
        M2MAuthMixin.__init__(self, m2m_config)

    async def get_current_user(self, request) -> Optional["CurrentUser"]:
        """统一的用户获取逻辑"""
        # 1. 尝试用户认证
        from bento_security.providers.logto import extract_bearer_token

        token = extract_bearer_token(request)
        if token:
            user_info = await self._verify_user_token(token)
            if user_info:
                return self._create_user_from_token(user_info)

        # 2. 尝试 M2M 认证
        if self.should_use_m2m_auth(request):
            return await self.authenticate_m2m(request)

        return None

    async def get_current_tenant(self, request):
        """租户获取逻辑"""
        # 实现 Auth0 特有的租户逻辑（如果支持）
        pass

    async def _verify_user_token(self, token: str) -> dict | None:
        """验证用户 JWT 令牌"""
        # Auth0 特有的用户令牌验证逻辑
        pass

    def _create_user_from_token(self, token_info: dict) -> "CurrentUser":
        """从令牌创建用户对象"""
        from bento_security.models import CurrentUser

        return CurrentUser(
            id=token_info.get("sub", ""),
            username=token_info.get("nickname", ""),
            email=token_info.get("email"),
            permissions=token_info.get("permissions", []),
            roles=token_info.get("roles", []),
            metadata={"token_type": "access_token"},
        )


class KeycloakAuthProvider(AuthProvider, M2MAuthMixin):
    """Keycloak 认证提供器 - 使用通用 M2M 支持"""

    def __init__(
        self,
        server_url: str,
        realm: str,
        client_id: str,
        client_secret: str | None = None,
    ):
        self.server_url = server_url.rstrip("/")
        self.realm = realm
        self.client_id = client_id
        self.client_secret = client_secret

        # 初始化 M2M 配置
        m2m_config = None
        if client_secret:
            m2m_config = M2MConfig(
                token_endpoint=f"{self.server_url}/realms/{realm}/protocol/openid-connect/token",
                jwks_endpoint=f"{self.server_url}/realms/{realm}/protocol/openid-connect/certs",
                client_id=client_id,
                client_secret=client_secret,
                issuer=f"{self.server_url}/realms/{realm}",
            )

        # 调用 M2M Mixin 初始化
        M2MAuthMixin.__init__(self, m2m_config)

    async def get_current_user(self, request) -> Optional["CurrentUser"]:
        """统一的用户获取逻辑"""
        # 1. 尝试用户认证
        from bento_security.providers.logto import extract_bearer_token

        token = extract_bearer_token(request)
        if token:
            user_info = await self._verify_user_token(token)
            if user_info:
                return self._create_user_from_token(user_info)

        # 2. 尝试 M2M 认证
        if self.should_use_m2m_auth(request):
            return await self.authenticate_m2m(request)

        return None

    async def get_current_tenant(self, request):
        """租户获取逻辑"""
        # 实现 Keycloak 特有的租户逻辑
        pass

    async def _verify_user_token(self, token: str) -> dict | None:
        """验证用户 JWT 令牌"""
        # Keycloak 特有的用户令牌验证逻辑
        pass

    def _create_user_from_token(self, token_info: dict) -> "CurrentUser":
        """从令牌创建用户对象"""
        from bento_security.models import CurrentUser

        return CurrentUser(
            id=token_info.get("sub", ""),
            username=token_info.get("preferred_username", ""),
            email=token_info.get("email"),
            permissions=token_info.get("permissions", []),
            roles=token_info.get("roles", []),
            metadata={"token_type": "access_token"},
        )


# ============= 使用示例 =============

# Logto 使用示例（保持向后兼容）
logto_provider = LogtoAuthProvider(
    endpoint="https://your-app.logto.app",
    app_id="your-app-id",
    app_secret="your-app-secret",  # 支持 M2M
)

# Auth0 使用示例
auth0_provider = Auth0AuthProvider(
    domain="your-domain.auth0.com",
    client_id="your-client-id",
    client_secret="your-client-secret",  # 支持 M2M
    audience="https://api.example.com",
)

# Keycloak 使用示例
keycloak_provider = KeycloakAuthProvider(
    server_url="https://keycloak.example.com",
    realm="your-realm",
    client_id="your-client-id",
    client_secret="your-client-secret",  # 支持 M2M
)

# 所有提供器都支持相同的 M2M 接口
providers = [logto_provider, auth0_provider, keycloak_provider]
for provider in providers:
    print(f"M2M 支持: {provider.supports_m2m()}")
