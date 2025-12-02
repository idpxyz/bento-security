# 🚀 快速开始 - 新项目直接重构的最佳实践

这是一个**生产就绪**的 FastAPI 项目结构，展示如何正确使用 bento-security。

## ✨ 为什么这个架构更好？

### **问题：直接依赖具体平台**
```python
# ❌ 不好的做法
from bento_security.providers.logto import LogtoAuthProvider

provider = LogtoAuthProvider(...)  # 硬编码
user = await provider.get_current_user(request)
```

**缺点**：
- 切换平台需要修改代码
- 难以测试
- 违反 SOLID 原则

### **解决：依赖抽象 + 配置驱动**
```python
# ✅ 好的做法
async def get_current_user(
    auth_provider: Annotated[AuthProvider, Depends(get_auth_provider)]
) -> CurrentUser:
    return await auth_provider.get_current_user(request)
```

**优点**：
- 切换平台只需改配置
- 易于测试（Mock Provider）
- 符合 SOLID 原则

---

## 📁 项目结构说明

```
app/
├── config/
│   ├── settings.py      # 环境变量管理
│   └── auth.py          # ⚠️ 唯一知道具体平台的地方
│
├── core/
│   └── dependencies.py  # 提供抽象接口
│
├── api/
│   ├── deps.py          # API 层依赖（get_current_user）
│   └── v1/
│       └── products.py  # ✅ 业务代码（完全不知道平台）
│
└── main.py              # 应用入口
```

### **关键分层**

| 层级 | 职责 | 知道具体平台吗？ |
|------|------|----------------|
| **配置层** (`auth.py`) | 创建认证提供器 | ✅ 是 |
| **依赖注入层** (`dependencies.py`) | 提供抽象接口 | ❌ 否 |
| **API 层** (`deps.py`) | 提供用户对象 | ❌ 否 |
| **业务层** (`products.py`) | 业务逻辑 | ❌ 否 |

---

## 🎯 核心文件解析

### 1. **配置层** - 唯一知道平台的地方

```python
# app/config/auth.py
def create_auth_provider() -> AuthProvider:
    platform = settings.auth_platform
    
    if platform == "logto":
        return LogtoAuthProvider(...)  # 具体实现
    elif platform == "auth0":
        return Auth0AuthProvider(...)  # 具体实现
    # ...
```

### 2. **依赖注入层** - 提供抽象接口

```python
# app/core/dependencies.py
@lru_cache
def get_auth_provider() -> AuthProvider:  # 返回抽象接口！
    return create_auth_provider()
```

### 3. **API 层** - 提供通用依赖

```python
# app/api/deps.py
async def get_current_user(
    provider: Annotated[AuthProvider, Depends(get_auth_provider)]
) -> CurrentUser:
    user = await provider.get_current_user(request)
    if not user:
        raise HTTPException(401)
    return user
```

### 4. **业务层** - 完全解耦

```python
# app/api/v1/products.py
@router.post("/products")
async def create_product(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],  # ✅
    _: Annotated[None, Depends(require_permission("product:create"))],
):
    # 业务逻辑...
    # 完全不知道使用的是 Logto 还是 Auth0！
    pass
```

---

## 🔄 切换认证平台

### **使用 Logto**
```bash
# .env
AUTH_PLATFORM=logto
LOGTO_ENDPOINT=https://your-app.logto.app
LOGTO_APP_ID=xxx
LOGTO_APP_SECRET=xxx
```

### **切换到 Auth0**
```bash
# .env - 只需修改配置！
AUTH_PLATFORM=auth0
AUTH0_DOMAIN=your-tenant.auth0.com
AUTH0_CLIENT_ID=xxx
AUTH0_CLIENT_SECRET=xxx
AUTH0_AUDIENCE=https://api.example.com
```

### **需要修改代码吗？**
**答案：0 行！** 🎉

所有业务代码继续工作，不需要任何修改。

---

## 🧪 测试

测试同样简单，不需要真实的认证服务：

```python
# tests/conftest.py
class MockAuthProvider(AuthProvider):
    async def get_current_user(self, request):
        return CurrentUser(id="test", username="test", ...)

@pytest.fixture
def client():
    app.dependency_overrides[get_auth_provider] = lambda: MockAuthProvider()
    return TestClient(app)

# tests/test_api.py
def test_create_product(client):
    response = client.post("/api/v1/products/", json={...})
    assert response.status_code == 201
```

---

## 📋 完整的开发流程

### **1. 初始化项目**
```bash
# 复制项目结构
cp -r examples/modern_fastapi_app my_project
cd my_project

# 安装依赖
pip install fastapi uvicorn bento-security pydantic-settings
```

### **2. 配置环境变量**
```bash
cp .env.example .env
# 编辑 .env，填写你的认证平台配置
```

### **3. 运行应用**
```bash
uvicorn app.main:app --reload
```

### **4. 测试 API**

**用户认证**：
```bash
curl -H "Authorization: Bearer <user-token>" \
     http://localhost:8000/api/v1/products/
```

**M2M 认证**：
```bash
curl -H "X-M2M-Auth: true" \
     http://localhost:8000/api/v1/products/
```

### **5. 运行测试**
```bash
pytest tests/ -v
```

---

## 💡 关键优势

### **1. 完全解耦**
```
业务代码 → 不知道具体平台
   ↓
依赖注入 → 只知道抽象接口
   ↓
配置层 → 知道具体平台（唯一）
```

### **2. 切换平台**
- 修改 `.env` 文件
- 重启应用
- ✅ 完成！（0 行代码修改）

### **3. 易于测试**
- Mock `AuthProvider`
- 不需要真实服务
- 快速且可靠

### **4. 类型安全**
- 完整的类型注解
- IDE 自动补全
- 编译时检查

### **5. 可扩展**
- 新增认证平台：只修改 `auth.py`
- 新增业务功能：复用现有依赖
- 多租户支持：动态选择 Provider

---

## 🎯 核心价值总结

| 场景 | 传统方式 | 这个架构 |
|------|---------|---------|
| **切换平台** | 修改大量代码 | 改配置文件 |
| **测试** | 需要真实服务 | Mock Provider |
| **新增平台** | 重写认证逻辑 | 实现接口即可 |
| **多租户** | 难以支持 | 轻松支持 |
| **代码耦合** | 强耦合 | 完全解耦 |

---

## 📚 下一步

1. **查看代码**：阅读各个文件的实现
2. **运行示例**：启动应用并测试
3. **自定义**：根据你的需求修改
4. **部署**：使用 Docker 或其他方式部署

---

## ✅ 这就是新项目的最佳实践！

- **不需要向后兼容** → 直接用最佳架构
- **完全解耦** → 业务代码与认证技术分离
- **易于测试** → Mock 简单直接
- **生产就绪** → 遵循 FastAPI 最佳实践
- **符合 SOLID** → 优秀的软件设计

**开始构建你的应用吧！** 🚀
