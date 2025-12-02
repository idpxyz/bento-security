# 认证提供器架构改进提案

## 问题：M2M 支持不够通用

### 当前问题
1. M2M 功能只在 `LogtoAuthProvider` 中实现
2. `AuthProvider` 基类缺少 M2M 接口定义  
3. 其他认证提供器无法复用 M2M 逻辑
4. 违反了开闭原则（对扩展开放，对修改封闭）

## 解决方案

### 方案 1：扩展 AuthProvider 接口 ⭐ (推荐)

```python
from abc import ABC, abstractmethod
from typing import Optional

class AuthProvider(ABC):
    """通用认证提供器接口"""
    
    # 现有方法
    @abstractmethod
    async def get_current_user(self, request: Request) -> CurrentUser | None:
        """获取当前用户（支持用户+M2M认证）"""
        pass
    
    @abstractmethod
    async def get_current_tenant(self, request: Request) -> CurrentTenant | None:
        """获取当前租户"""
        pass
    
    # 新增：M2M 支持接口
    def supports_m2m(self) -> bool:
        """是否支持 M2M 认证"""
        return False  # 默认不支持
    
    async def authenticate_m2m(self, request: Request) -> CurrentUser | None:
        """M2M 认证（可选实现）"""
        return None  # 默认不支持
    
    async def get_m2m_access_token(
        self, 
        client_id: str, 
        client_secret: str,
        resource: Optional[str] = None
    ) -> str | None:
        """获取 M2M 访问令牌（可选实现）"""
        return None
```

### 方案 2：创建 M2M Mixin

```python
class M2MAuthMixin:
    """M2M 认证混合类"""
    
    @abstractmethod
    async def get_m2m_access_token(self, client_id: str, client_secret: str) -> str | None:
        """获取 M2M token"""
        pass
    
    @abstractmethod  
    async def verify_m2m_token(self, token: str) -> dict | None:
        """验证 M2M token"""
        pass
    
    def _create_m2m_user(self, token_info: dict, request: Request) -> CurrentUser:
        """创建机器用户（通用逻辑）"""
        return CurrentUser(
            id=f"m2m:{token_info.get('client_id')}",
            username=f"machine-{token_info.get('client_id')}",
            email=None,
            permissions=token_info.get('permissions', []),
            roles=['machine'] + token_info.get('roles', []),
            tenant_id=request.headers.get("X-Tenant-ID"),
            metadata={
                "type": "machine",
                "client_id": token_info.get('client_id'),
                "token_type": "client_credentials",
                "auth_method": "m2m",
            }
        )

# 使用 Mixin
class LogtoAuthProvider(AuthProvider, M2MAuthMixin):
    # 实现 M2M 方法
    pass

class Auth0AuthProvider(AuthProvider, M2MAuthMixin):
    # 实现 M2M 方法  
    pass
```

### 方案 3：基于配置的通用实现

```python
from dataclasses import dataclass

@dataclass
class M2MConfig:
    """M2M 配置"""
    token_endpoint: str
    jwks_endpoint: str
    client_id: str
    client_secret: str
    resource: Optional[str] = None
    grant_type: str = "client_credentials"

class UniversalM2MProvider:
    """通用 M2M 认证提供器"""
    
    def __init__(self, config: M2MConfig):
        self.config = config
    
    async def get_access_token(self) -> str | None:
        """OAuth 2.0 Client Credentials 通用实现"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.config.token_endpoint,
                data={
                    "grant_type": self.config.grant_type,
                    "client_id": self.config.client_id,
                    "client_secret": self.config.client_secret,
                    "resource": self.config.resource,
                }
            )
            if response.status_code == 200:
                return response.json().get("access_token")
        return None
    
    async def verify_token(self, token: str) -> dict | None:
        """JWT 验证通用实现"""
        # 使用 PyJWT + JWKS 验证
        pass

# 各提供器使用通用实现
class LogtoAuthProvider(AuthProvider):
    def __init__(self, endpoint: str, app_id: str, app_secret: str):
        self.m2m = UniversalM2MProvider(M2MConfig(
            token_endpoint=f"{endpoint}/oidc/token",
            jwks_endpoint=f"{endpoint}/oidc/jwks", 
            client_id=app_id,
            client_secret=app_secret,
        ))

class Auth0AuthProvider(AuthProvider):
    def __init__(self, domain: str, client_id: str, client_secret: str):
        self.m2m = UniversalM2MProvider(M2MConfig(
            token_endpoint=f"https://{domain}/oauth/token",
            jwks_endpoint=f"https://{domain}/.well-known/jwks.json",
            client_id=client_id,
            client_secret=client_secret,
        ))
```

## 推荐的实现步骤

### 步骤 1：扩展 AuthProvider 接口

1. 在 `AuthProvider` 中添加 M2M 相关的可选方法
2. 提供默认实现（返回不支持）
3. 更新 `LogtoAuthProvider` 实现这些方法

### 步骤 2：实现通用 M2M 逻辑

1. 创建 `M2MAuthMixin` 或 `UniversalM2MProvider`
2. 提取 M2M 相关的通用逻辑
3. 支持标准 OAuth 2.0 Client Credentials 流程

### 步骤 3：添加其他认证提供器

1. 实现 `Auth0AuthProvider`
2. 实现 `KeycloakAuthProvider`  
3. 验证 M2M 功能在不同提供器下工作正常

### 步骤 4：向后兼容性

1. 保持现有 `LogtoAuthProvider` API 不变
2. 新的 M2M 接口作为可选功能
3. 逐步迁移到新的通用接口

## 具体的代码改进

### 改进后的 AuthProvider

```python
class AuthProvider(ABC):
    # 现有方法保持不变
    @abstractmethod
    async def get_current_user(self, request: Request) -> CurrentUser | None: ...
    
    # 新增：M2M 支持查询
    def supports_m2m(self) -> bool:
        """检查是否支持 M2M 认证"""
        return hasattr(self, 'get_m2m_access_token')
    
    # 新增：可选的 M2M 方法
    async def get_m2m_access_token(
        self,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        resource: Optional[str] = None
    ) -> str | None:
        """获取 M2M 访问令牌（可选实现）"""
        return None
    
    async def verify_m2m_token(self, token: str) -> dict | None:
        """验证 M2M 令牌（可选实现）"""
        return None
    
    def should_use_m2m_auth(self, request: Request) -> bool:
        """判断是否应该使用 M2M 认证（可选实现）"""
        return False
```

### 通用的认证逻辑

```python
# 在 get_current_user 中使用通用逻辑
async def get_current_user(self, request: Request) -> CurrentUser | None:
    # 1. 尝试用户认证
    user_token = extract_bearer_token(request)
    if user_token:
        user_info = await self.verify_user_token(user_token)
        if user_info:
            return self.create_user_from_token(user_info)
    
    # 2. 尝试 M2M 认证（如果支持）
    if self.supports_m2m() and self.should_use_m2m_auth(request):
        return await self.authenticate_m2m(request)
    
    return None
```

## 优势

### 1. 通用性
- 支持多种认证提供器
- 标准化 M2M 接口
- 可扩展架构

### 2. 向后兼容
- 现有代码无需修改
- 渐进式升级路径

### 3. 可维护性  
- 通用逻辑复用
- 清晰的接口定义
- 易于添加新提供器

### 4. 标准化
- 遵循 OAuth 2.0 标准
- 统一的 M2M 实现模式

## 结论

推荐采用 **方案 1（扩展 AuthProvider 接口）+ 方案 2（M2M Mixin）** 的组合：

1. 扩展 `AuthProvider` 定义标准接口
2. 创建 `M2MAuthMixin` 提供通用实现
3. 各认证提供器继承 Mixin 获得 M2M 能力
4. 保持向后兼容性

这样既解决了通用性问题，又保持了良好的架构设计。
