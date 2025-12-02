# 实际应用中的认证架构：关注点分离

## 🎯 核心问题：业务代码应该关注 Logto 还是 Auth0 吗？

**答案：都不应该！业务代码只关心"认证"这个抽象概念。**

---

## 📊 架构对比

### ❌ **错误架构：业务代码直接依赖具体平台**

```
┌─────────────────────────────────────────┐
│         业务代码 (FastAPI Routes)        │
│                                         │
│  ❌ from logto import LogtoAuthProvider │
│  ❌ provider = LogtoAuthProvider(...)   │
│  ❌ user = provider.get_current_user()  │
└─────────────────────────────────────────┘
                  ↓ 直接依赖
┌─────────────────────────────────────────┐
│        LogtoAuthProvider (具体实现)      │
└─────────────────────────────────────────┘
```

**问题**：
- 🔴 切换认证平台需要修改大量业务代码
- 🔴 测试困难（需要真实的 Logto 连接）
- 🔴 违反依赖倒置原则
- 🔴 无法支持多租户使用不同认证平台

---

### ✅ **正确架构：依赖抽象 + 配置驱动**

```
┌─────────────────────────────────────────┐
│         业务代码 (FastAPI Routes)        │
│                                         │
│  ✅ current_user: CurrentUser           │
│  ✅ 只依赖抽象的用户对象                 │
│  ✅ 不知道也不关心认证平台               │
└─────────────────────────────────────────┘
                  ↓ 依赖注入
┌─────────────────────────────────────────┐
│      依赖注入层 (get_current_user)       │
│   provider: AuthProvider (抽象接口)     │
└─────────────────────────────────────────┘
                  ↓ 配置决定
┌──────────────┬──────────────┬───────────┐
│ LogtoProvider│ Auth0Provider│ MockProvider│
│  (配置层创建)│  (配置层创建)│   (测试用)  │
└──────────────┴──────────────┴───────────┘
```

**优势**：
- ✅ 业务代码与认证平台完全解耦
- ✅ 切换平台只需改配置（环境变量）
- ✅ 易于测试（Mock Provider）
- ✅ 符合 SOLID 原则
- ✅ 可以支持多租户动态认证平台

---

## 💡 实际应用中的关注点分离

### **1. 配置层（Infrastructure）**
**职责**：决定使用哪个认证平台

```python
# config.py - 只有这里知道具体平台
def create_auth_provider() -> AuthProvider:
    platform = os.getenv("AUTH_PLATFORM", "logto")
    
    if platform == "logto":
        return LogtoAuthProvider(...)  # 具体实现
    elif platform == "auth0":
        return Auth0AuthProvider(...)  # 具体实现
```

**关注点**：
- 🎯 环境配置
- 🎯 具体平台的初始化参数
- 🎯 认证平台的技术细节

---

### **2. 依赖注入层（Application）**
**职责**：提供抽象接口给业务代码

```python
# dependencies.py - 提供抽象接口
async def get_current_user(
    provider: Annotated[AuthProvider, Depends(get_auth_provider)]
) -> CurrentUser:
    user = await provider.get_current_user(request)
    if not user:
        raise HTTPException(401)
    return user
```

**关注点**：
- 🎯 抽象接口（AuthProvider）
- 🎯 依赖注入机制
- 🎯 通用的认证流程

---

### **3. 业务层（Domain）**
**职责**：实现业务逻辑

```python
# routes.py - 业务代码完全不知道平台
@app.post("/products")
async def create_product(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    data: dict
):
    # ✅ 只关心用户的权限和业务逻辑
    if not current_user.has_permission("product:create"):
        raise HTTPException(403)
    
    # 业务逻辑...
    return {"created_by": current_user.username}
```

**关注点**：
- 🎯 业务规则
- 🎯 用户权限
- 🎯 领域逻辑
- ❌ **不关心**认证平台（Logto/Auth0/Keycloak...）

---

## 🔄 切换认证平台的过程

### **使用 Logto**
```bash
# .env
AUTH_PLATFORM=logto
LOGTO_ENDPOINT=https://your-app.logto.app
LOGTO_APP_ID=your-app-id
LOGTO_APP_SECRET=your-secret
```

### **切换到 Auth0**
```bash
# .env - 只需修改配置！
AUTH_PLATFORM=auth0
AUTH0_DOMAIN=your-tenant.auth0.com
AUTH0_CLIENT_ID=your-client-id
AUTH0_CLIENT_SECRET=your-secret
AUTH0_AUDIENCE=https://api.example.com
```

### **业务代码需要修改多少行？**
```python
# 答案：0 行！
# 业务代码完全不需要修改！

@app.post("/products")
async def create_product(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    data: dict
):
    # 这个函数不知道也不关心认证平台
    # 无论是 Logto、Auth0 还是其他任何平台
    if not current_user.has_permission("product:create"):
        raise HTTPException(403)
    return {"created_by": current_user.username}
```

---

## 🎭 高级场景：多租户使用不同认证平台

某些企业级应用可能需要支持：
- 租户 A 使用 Logto
- 租户 B 使用 Auth0
- 租户 C 使用企业内部 SSO

```python
def get_auth_provider(request: Request) -> AuthProvider:
    """根据租户动态选择认证平台"""
    tenant_id = request.headers.get("X-Tenant-ID")
    
    # 从数据库查询租户的认证配置
    tenant_config = get_tenant_auth_config(tenant_id)
    
    if tenant_config.platform == "logto":
        return LogtoAuthProvider(**tenant_config.logto_settings)
    elif tenant_config.platform == "auth0":
        return Auth0AuthProvider(**tenant_config.auth0_settings)
    # ...
```

**业务代码依然不需要改变！**因为它们只依赖抽象的 `CurrentUser`。

---

## 📚 设计原则

### **依赖倒置原则 (DIP)**
> 高层模块不应该依赖低层模块，两者都应该依赖抽象

```
业务层 (高层)  →  依赖  →  AuthProvider (抽象)
                              ↑
LogtoProvider (低层)  →  实现  →  AuthProvider
Auth0Provider (低层)  →  实现  →  AuthProvider
```

### **开放封闭原则 (OCP)**
> 对扩展开放，对修改封闭

- ✅ 新增 Auth0Provider：扩展，不修改现有代码
- ✅ 新增 KeycloakProvider：扩展，不修改现有代码
- ✅ 业务逻辑：封闭，不因认证平台变化而修改

### **单一职责原则 (SRP)**
- **配置层**：负责创建具体 Provider
- **依赖注入层**：负责提供抽象接口
- **业务层**：负责业务逻辑
- 各层职责清晰，互不干扰

---

## 🎯 总结

### **问题**：在实际应用中我们关注是 Logto 还是 Auth0 吗？

### **答案**：

| 层级 | 关注点 |
|------|--------|
| **配置层** | ✅ 关注具体平台（Logto/Auth0） |
| **依赖注入层** | ⚠️ 只关注抽象接口（AuthProvider） |
| **业务层** | ❌ 完全不关注认证平台 |
| **测试层** | ✅ 使用 Mock，不关注真实平台 |

### **核心价值**：

1. **解耦**：业务逻辑与认证技术完全分离
2. **灵活**：切换认证平台无需修改业务代码
3. **可测试**：轻松 Mock，不依赖真实服务
4. **可扩展**：新增认证平台只需实现接口
5. **企业级**：支持多租户不同认证策略

### **这就是我们重构 M2M 的核心价值！**

通过 `M2MAuthMixin`，我们让不同的认证平台（Logto、Auth0、Keycloak...）共享相同的 M2M 逻辑，而业务代码完全不需要知道这些细节。它们只需要知道："我需要一个认证过的用户对象"。

这就是优秀软件架构的力量！🚀
