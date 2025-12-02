# 🎯 框架无关的认证架构

## 📋 **设计原则**

**bento-security 被重新设计为框架无关的认证库**，不强制依赖任何特定的 Web 框架。

### **核心优势** ✨

1. **🔌 插件化设计**：支持 FastAPI、Django、Flask 等任何框架
2. **🎯 轻量核心**：核心库不依赖 Web 框架
3. **🔄 灵活集成**：通过适配器模式集成不同框架
4. **📦 可选依赖**：只安装你需要的框架支持

---

## 📦 **安装方式**

### **核心库（框架无关）**
```bash
pip install bento-security
```

**包含**：
- 🔐 JWT 认证验证
- 🤖 M2M 认证支持  
- 👤 用户/租户模型
- 🔒 安全上下文管理
- 🔄 多认证提供器（Logto, Auth0）

### **FastAPI 集成**
```bash
pip install bento-security[fastapi]
```

**额外包含**：
- 🚀 FastAPI 中间件
- 📊 Swagger UI 认证界面
- 🔧 依赖注入助手

### **完整安装**
```bash
pip install bento-security[all]
```

---

## 🏗️ **架构设计**

### **分层架构**

```
┌─────────────────────────────────────────┐
│          Web Framework Layer            │
│    (FastAPI, Django, Flask, etc.)      │
└─────────────────┬───────────────────────┘
                  │ 框架特定适配器
┌─────────────────▼───────────────────────┐
│        Framework Adapters Layer        │
│     (FastAPIRequestAdapter, etc.)      │
└─────────────────┬───────────────────────┘
                  │ 抽象接口
┌─────────────────▼───────────────────────┐
│         Abstract Interface Layer       │
│          (RequestLike, URLLike)        │
└─────────────────┬───────────────────────┘
                  │ 统一接口
┌─────────────────▼───────────────────────┐
│        Core Authentication Layer       │
│     (AuthProvider, SecurityContext)    │
└─────────────────────────────────────────┘
```

### **接口抽象**

#### **RequestLike 接口**
```python
from abc import ABC, abstractmethod
from typing import Mapping

class RequestLike(ABC):
    """框架无关的请求接口"""
    
    @property
    @abstractmethod
    def headers(self) -> Mapping[str, str]:
        """获取请求头部"""
        ...
    
    @property
    @abstractmethod  
    def url(self) -> URLLike:
        """获取请求 URL"""
        ...
```

---

## 🔧 **使用示例**

### **1. FastAPI 集成**

```python
from fastapi import FastAPI, Depends, Request
from bento_security.abstractions import FastAPIRequestAdapter
from bento_security.providers.logto import LogtoAuthProvider

app = FastAPI()

# 创建认证提供器（框架无关）
auth_provider = LogtoAuthProvider(
    endpoint="https://your-app.logto.app",
    app_id="your-app-id", 
    app_secret="your-secret"
)

async def get_current_user(request: Request):
    """获取当前用户（使用适配器）"""
    # 将 FastAPI Request 适配为框架无关的 RequestLike
    request_adapter = FastAPIRequestAdapter(request)
    
    # 使用框架无关的认证逻辑
    return await auth_provider.get_current_user(request_adapter)

@app.get("/protected")
async def protected_endpoint(
    user = Depends(get_current_user)
):
    return {"user": user.id, "message": "Protected data"}
```

### **2. Django 集成**

```python
from django.http import HttpRequest
from bento_security.abstractions import RequestLike, URLLike  
from bento_security.providers.logto import LogtoAuthProvider

class DjangoRequestAdapter(RequestLike):
    """Django Request 适配器"""
    
    def __init__(self, django_request: HttpRequest):
        self._request = django_request
    
    @property
    def headers(self):
        return self._request.headers
    
    @property
    def url(self):
        return DjangoURLAdapter(self._request)

# 创建认证提供器（同样的代码！）
auth_provider = LogtoAuthProvider(
    endpoint="https://your-app.logto.app",
    app_id="your-app-id",
    app_secret="your-secret"
)

def auth_middleware(get_response):
    """Django 中间件"""
    
    def middleware(request):
        # 适配请求
        request_adapter = DjangoRequestAdapter(request)
        
        # 使用相同的认证逻辑
        user = await auth_provider.get_current_user(request_adapter)
        request.user = user
        
        response = get_response(request)
        return response
    
    return middleware
```

### **3. Flask 集成**

```python
from flask import Flask, request, g
from bento_security.abstractions import RequestLike
from bento_security.providers.logto import LogtoAuthProvider

class FlaskRequestAdapter(RequestLike):
    """Flask Request 适配器"""
    
    @property
    def headers(self):
        return request.headers
    
    @property
    def url(self):
        return FlaskURLAdapter(request)

app = Flask(__name__)

# 相同的认证提供器
auth_provider = LogtoAuthProvider(
    endpoint="https://your-app.logto.app",
    app_id="your-app-id",
    app_secret="your-secret"
)

@app.before_request
async def load_user():
    """Flask 请求前置处理"""
    request_adapter = FlaskRequestAdapter()
    g.user = await auth_provider.get_current_user(request_adapter)

@app.route("/protected")
def protected():
    if not g.user:
        return {"error": "Unauthorized"}, 401
    return {"user": g.user.id, "message": "Protected data"}
```

---

## 🎯 **核心价值**

### **1. 业务逻辑复用** ♻️

**相同的认证逻辑**可以在**不同框架**中使用：

```python
# 这段代码在 FastAPI、Django、Flask 中都一样！
auth_provider = LogtoAuthProvider(...)
user = await auth_provider.get_current_user(request_adapter)

if user and user.has_permission("admin"):
    # 执行管理员操作
    pass
```

### **2. 轻量级依赖** 📦

```bash
# 只需要核心认证功能？
pip install bento-security  # 不包含任何 Web 框架

# 需要 FastAPI 集成？  
pip install bento-security[fastapi]  # 仅添加 FastAPI

# 需要多框架支持？
pip install bento-security[all]  # 包含所有适配器
```

### **3. 测试友好** 🧪

```python
# 创建测试用的 Mock Request
class MockRequest(RequestLike):
    def __init__(self, headers: dict):
        self._headers = headers
    
    @property
    def headers(self):
        return self._headers

# 测试认证逻辑（框架无关）
async def test_authentication():
    mock_request = MockRequest({"Authorization": "Bearer token"})
    user = await auth_provider.get_current_user(mock_request)
    assert user.id == "expected_user_id"
```

---

## 🔄 **迁移指南**

### **从强依赖 FastAPI 迁移**

#### **Before（强依赖）** ❌
```python
from fastapi import Request  # 强制依赖 FastAPI
from bento_security.providers.logto import LogtoAuthProvider

async def get_user(request: Request):  # 绑定到 FastAPI
    return await auth_provider.get_current_user(request)
```

#### **After（框架无关）** ✅
```python
from bento_security.abstractions import RequestLike, FastAPIRequestAdapter
from bento_security.providers.logto import LogtoAuthProvider

async def get_user(request):  # 可以是任何框架的 request
    # 适配为标准接口
    if hasattr(request, 'headers'):  # FastAPI Request
        request_adapter = FastAPIRequestAdapter(request)
    elif hasattr(request, 'META'):  # Django HttpRequest  
        request_adapter = DjangoRequestAdapter(request)
    # ... 其他框架适配
    
    # 统一的认证逻辑
    return await auth_provider.get_current_user(request_adapter)
```

---

## 📊 **对比总结**

| 方面 | 强依赖设计 ❌ | 框架无关设计 ✅ |
|------|----------------|------------------|
| **框架绑定** | 强制 FastAPI | 支持任何框架 |
| **安装大小** | 包含 FastAPI | 按需安装 |
| **业务复用** | 框架特定 | 完全复用 |
| **测试难度** | 需要 FastAPI | Mock 友好 |
| **维护成本** | 每框架重写 | 一次开发处处运行 |
| **学习曲线** | 绑定框架 API | 抽象接口 |

---

## 🚀 **后续扩展**

### **计划支持的框架适配器**

1. **✅ FastAPI** - 已实现
2. **🔄 Django** - 开发中
3. **🔄 Flask** - 开发中  
4. **📋 Sanic** - 计划中
5. **📋 Starlette** - 计划中

### **社区贡献**

欢迎为其他框架贡献适配器！

```python
# 适配器模板
class YourFrameworkAdapter(RequestLike):
    def __init__(self, framework_request):
        self._request = framework_request
    
    @property
    def headers(self):
        # 适配你的框架的 headers
        return self._request.headers
    
    @property  
    def url(self):
        # 适配你的框架的 URL
        return YourFrameworkURLAdapter(self._request.url)
```

---

## 🎉 **总结**

**bento-security 现在是真正框架无关的认证库！**

- 🔌 **插件化**：支持任何 Web 框架
- 📦 **轻量级**：按需安装依赖
- ♻️ **可复用**：一次编写，处处运行
- 🧪 **易测试**：标准接口，Mock 友好
- 🔄 **易迁移**：渐进式升级

**不再被 FastAPI 绑定，享受真正的架构自由！** ✨
