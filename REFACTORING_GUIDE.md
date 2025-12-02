# 🎯 新项目重构指南 - 直接用最佳实践

> **适用场景**：新项目，不考虑向后兼容

## 📊 重构前 vs 重构后

### ❌ **重构前：直接依赖具体平台**

```python
# 业务代码
from bento_security.providers.logto import LogtoAuthProvider

class ProductService:
    def __init__(self):
        self.auth = LogtoAuthProvider(
            endpoint="https://xxx.logto.app",
            app_id="xxx",
            app_secret="xxx"
        )
    
    async def create_product(self, request):
        user = await self.auth.get_current_user(request)
        if not user:
            raise HTTPException(401)
        # 业务逻辑...
```

**问题**：
- 🔴 业务代码硬编码了 Logto
- 🔴 切换平台需要修改所有业务代码
- 🔴 测试困难（需要真实 Logto 连接）
- 🔴 违反依赖倒置原则

---

### ✅ **重构后：依赖抽象 + 配置驱动**

```python
# 1. 配置层（唯一知道平台的地方）
# app/config/auth.py
def create_auth_provider() -> AuthProvider:
    if settings.auth_platform == "logto":
        return LogtoAuthProvider(...)
    elif settings.auth_platform == "auth0":
        return Auth0AuthProvider(...)

# 2. 依赖注入层
# app/core/dependencies.py
def get_auth_provider() -> AuthProvider:
    return create_auth_provider()

# 3. API 层
# app/api/deps.py
async def get_current_user(
    provider: Annotated[AuthProvider, Depends(get_auth_provider)]
) -> CurrentUser:
    user = await provider.get_current_user(request)
    if not user:
        raise HTTPException(401)
    return user

# 4. 业务层（完全解耦！）
# app/api/v1/products.py
@router.post("/products")
async def create_product(
    current_user: Annotated[CurrentUser, Depends(get_current_user)]
):
    # ✅ 不知道也不关心认证平台！
    # 业务逻辑...
```

**优势**：
- ✅ 业务代码完全解耦
- ✅ 切换平台 = 改环境变量
- ✅ 测试简单（Mock Provider）
- ✅ 符合 SOLID 原则

---

## 🚀 重构步骤（5步完成）

### **Step 1: 创建配置层**

创建 `app/config/settings.py`:
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    auth_platform: str = "logto"  # 或 "auth0"
    
    # Logto 配置
    logto_endpoint: str | None = None
    logto_app_id: str | None = None
    logto_app_secret: str | None = None
    
    # Auth0 配置
    auth0_domain: str | None = None
    auth0_client_id: str | None = None
    auth0_client_secret: str | None = None
    auth0_audience: str | None = None
    
    class Config:
        env_file = ".env"

settings = Settings()
```

创建 `app/config/auth.py`:
```python
from bento_security.providers.base import AuthProvider
from bento_security.providers.logto import LogtoAuthProvider
from bento_security.providers.auth0 import Auth0AuthProvider
from .settings import settings

def create_auth_provider() -> AuthProvider:
    """唯一知道具体平台的函数"""
    if settings.auth_platform == "logto":
        return LogtoAuthProvider(
            endpoint=settings.logto_endpoint,
            app_id=settings.logto_app_id,
            app_secret=settings.logto_app_secret,
        )
    elif settings.auth_platform == "auth0":
        return Auth0AuthProvider(
            domain=settings.auth0_domain,
            client_id=settings.auth0_client_id,
            client_secret=settings.auth0_client_secret,
            audience=settings.auth0_audience,
        )
    else:
        raise ValueError(f"Unsupported: {settings.auth_platform}")
```

### **Step 2: 创建依赖注入层**

创建 `app/core/dependencies.py`:
```python
from functools import lru_cache
from bento_security.providers.base import AuthProvider
from app.config.auth import create_auth_provider

@lru_cache
def get_auth_provider() -> AuthProvider:
    """返回认证提供器（抽象接口）"""
    return create_auth_provider()
```

### **Step 3: 创建 API 依赖**

创建 `app/api/deps.py`:
```python
from typing import Annotated
from fastapi import Depends, HTTPException, Request, status
from bento_security import CurrentUser
from bento_security.providers.base import AuthProvider
from app.core.dependencies import get_auth_provider

async def get_current_user(
    request: Request,
    auth_provider: Annotated[AuthProvider, Depends(get_auth_provider)],
) -> CurrentUser:
    """获取当前用户（通用依赖）"""
    user = await auth_provider.get_current_user(request)
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED)
    return user

def require_permission(permission: str):
    """需要特定权限的依赖工厂"""
    async def checker(
        current_user: Annotated[CurrentUser, Depends(get_current_user)]
    ):
        if not current_user.has_permission(permission):
            raise HTTPException(status.HTTP_403_FORBIDDEN)
    return checker
```

### **Step 4: 重构业务代码**

**Before**:
```python
@router.post("/products")
async def create_product(request: Request):
    provider = get_logto_provider()  # 直接依赖
    user = await provider.get_current_user(request)
    if not user:
        raise HTTPException(401)
    # 业务逻辑...
```

**After**:
```python
@router.post("/products")
async def create_product(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    _: Annotated[None, Depends(require_permission("product:create"))],
):
    # ✅ 业务逻辑（更简洁！）
    # 认证和权限检查已经在依赖中完成
```

### **Step 5: 配置环境变量**

创建 `.env`:
```bash
# 使用 Logto
AUTH_PLATFORM=logto
LOGTO_ENDPOINT=https://your-app.logto.app
LOGTO_APP_ID=your-app-id
LOGTO_APP_SECRET=your-secret

# 或使用 Auth0（只需修改这些！）
# AUTH_PLATFORM=auth0
# AUTH0_DOMAIN=your-tenant.auth0.com
# AUTH0_CLIENT_ID=your-client-id
# AUTH0_CLIENT_SECRET=your-secret
# AUTH0_AUDIENCE=https://api.example.com
```

---

## 📁 推荐的项目结构

```
your_project/
├── app/
│   ├── config/
│   │   ├── settings.py      # 环境变量
│   │   └── auth.py          # 认证配置（唯一知道平台）
│   ├── core/
│   │   └── dependencies.py  # 全局依赖注入
│   ├── api/
│   │   ├── deps.py          # API 依赖
│   │   └── v1/
│   │       └── *.py         # 业务路由（完全解耦）
│   └── main.py              # 应用入口
├── tests/
│   ├── conftest.py          # 测试配置
│   └── test_*.py            # 测试
├── .env.example
├── .env
└── requirements.txt
```

---

## 🎯 工作量评估

| 任务 | 工作量 | 说明 |
|------|--------|------|
| **创建配置层** | 🟢 30 分钟 | 2 个新文件 |
| **创建依赖注入** | 🟢 15 分钟 | 2 个新文件 |
| **重构业务路由** | 🟡 2-4 小时 | 取决于路由数量 |
| **更新测试** | 🟢 1-2 小时 | Mock Provider |
| **总计** | 🟡 **半天到1天** | 中等项目 |

---

## 🧪 测试策略

重构后测试变得**极其简单**：

```python
# tests/conftest.py
from bento_security.providers.base import AuthProvider
from bento_security import CurrentUser

class MockAuthProvider(AuthProvider):
    async def get_current_user(self, request):
        return CurrentUser(
            id="test-user",
            username="test",
            permissions=["product:create"],
            roles=["admin"],
        )

@pytest.fixture
def client():
    app.dependency_overrides[get_auth_provider] = lambda: MockAuthProvider()
    return TestClient(app)

# tests/test_api.py
def test_create_product(client):
    response = client.post("/api/v1/products/", json={...})
    assert response.status_code == 201  # ✅ 简单！
```

---

## ✅ 验证重构成功

重构完成后，验证这些：

### **1. 切换平台测试**
```bash
# 测试 Logto
AUTH_PLATFORM=logto uvicorn app.main:app

# 切换到 Auth0（无需修改代码）
AUTH_PLATFORM=auth0 uvicorn app.main:app

# ✅ 应该都能正常工作
```

### **2. 业务代码检查**
```bash
# 搜索业务代码中是否还有平台特定的导入
grep -r "from.*logto import" app/api/
grep -r "from.*auth0 import" app/api/

# ✅ 应该没有结果（除了 config/auth.py）
```

### **3. 测试覆盖**
```bash
pytest tests/ -v --cov=app

# ✅ 测试应该能在没有真实认证服务的情况下运行
```

---

## 💡 核心原则

### **依赖倒置原则 (DIP)**
> 高层模块不依赖低层模块，都依赖抽象

```
业务层 (高层) → 依赖 → AuthProvider (抽象)
                         ↑
LogtoProvider (低层) → 实现
Auth0Provider (低层) → 实现
```

### **单一职责原则 (SRP)**
- **配置层**: 创建具体 Provider
- **依赖注入层**: 提供抽象接口
- **业务层**: 实现业务逻辑

### **开放封闭原则 (OCP)**
- 对扩展开放：新增 Auth0 不修改业务代码
- 对修改封闭：业务逻辑不因平台变化而修改

---

## 🎉 重构完成！

现在你的应用：

- ✅ **完全解耦** - 业务不知道认证平台
- ✅ **配置驱动** - 切换平台改环境变量
- ✅ **易于测试** - Mock Provider 即可
- ✅ **生产就绪** - 符合最佳实践
- ✅ **可扩展** - 新增平台只需实现接口

**参考完整示例**：查看 `examples/modern_fastapi_app/` 📁

---

## 📚 更多资源

- [完整示例项目](examples/modern_fastapi_app/)
- [快速开始指南](examples/modern_fastapi_app/QUICKSTART.md)
- [架构对比文档](examples/architecture_comparison.md)
- [M2M 重构总结](M2M_REFACTORING_SUMMARY.md)

**开始重构你的项目吧！** 🚀
