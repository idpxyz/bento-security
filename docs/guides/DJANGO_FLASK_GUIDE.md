# 🐍 Django & Flask 集成指南

## 📦 **安装**

### **Django 项目**
```bash
pip install bento-security[django]
```

### **Flask 项目**
```bash
pip install bento-security[flask]
```

### **同时使用多个框架**
```bash
pip install bento-security[all]  # 包含 FastAPI, Django, Flask
```

---

## 🎯 **Django 集成**

### **1. 配置 Settings**

```python
# settings.py

INSTALLED_APPS = [
    # ... 其他 apps
]

MIDDLEWARE = [
    # ... 其他 middleware
    'bento_security.django.SecurityMiddleware',  # 添加到这里
]

# 配置认证提供器
from bento_security.providers.logto import LogtoAuthProvider

BENTO_AUTH_PROVIDER = LogtoAuthProvider(
    endpoint="https://your-app.logto.app",
    app_id="your-app-id",
    app_secret="your-secret",
    resource_indicator="https://api.example.com"
)
```

### **2. 使用装饰器保护视图**

```python
# views.py

from django.http import JsonResponse
from bento_security.django import (
    require_authentication,
    require_permission,
    get_current_user
)

# 需要认证
@require_authentication
async def protected_view(request):
    user = get_current_user(request)
    return JsonResponse({"user_id": user.id})

# 需要特定权限
@require_permission("product:create")
async def create_product(request):
    user = get_current_user(request)
    # 业务逻辑
    return JsonResponse({"status": "created"})
```

### **3. 手动权限检查**

```python
from bento_security.django import get_current_user

async def my_view(request):
    user = get_current_user(request)
    
    if not user:
        return JsonResponse({"error": "Authentication required"}, status=401)
    
    if not user.has_permission("admin:access"):
        return JsonResponse({"error": "Forbidden"}, status=403)
    
    # 业务逻辑
    return JsonResponse({"message": "Success"})
```

### **4. Django REST Framework 集成**

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from bento_security.django import get_current_user

class ProductViewSet(APIView):
    async def get(self, request):
        user = get_current_user(request)
        if not user:
            return Response({"error": "Unauthorized"}, status=401)
        
        # 业务逻辑
        return Response({"products": []})
```

---

## 🌶️ **Flask 集成**

### **1. 初始化应用**

```python
# app.py

from flask import Flask
from bento_security.flask import add_security_middleware
from bento_security.providers.logto import LogtoAuthProvider

app = Flask(__name__)

# 配置认证提供器
auth_provider = LogtoAuthProvider(
    endpoint="https://your-app.logto.app",
    app_id="your-app-id",
    app_secret="your-secret",
    resource_indicator="https://api.example.com"
)

# 添加安全中间件
add_security_middleware(app, auth_provider)
```

### **2. 使用装饰器保护路由**

```python
from flask import jsonify
from bento_security.flask import (
    require_authentication,
    require_permission,
    require_role,
    get_current_user
)

# 需要认证
@app.route("/protected")
@require_authentication
async def protected():
    user = get_current_user()
    return jsonify({"user_id": user.id})

# 需要特定权限
@app.route("/products", methods=["POST"])
@require_permission("product:create")
async def create_product():
    user = get_current_user()
    # 业务逻辑
    return jsonify({"status": "created"}), 201

# 需要特定角色
@app.route("/admin")
@require_role("admin")
async def admin_panel():
    user = get_current_user()
    return jsonify({"message": "Admin panel"})
```

### **3. 手动权限检查**

```python
from bento_security.flask import get_current_user

@app.route("/custom")
async def custom_check():
    user = get_current_user()
    
    if not user:
        return jsonify({"error": "Authentication required"}), 401
    
    # 检查多个权限
    if not user.has_all_permissions(["read", "write"]):
        return jsonify({"error": "Insufficient permissions"}), 403
    
    # 业务逻辑
    return jsonify({"message": "Success"})
```

### **4. 可选认证**

```python
@app.route("/optional-auth")
async def optional_auth():
    user = get_current_user()
    
    if user:
        return jsonify({"message": f"Welcome, {user.username}!"})
    else:
        return jsonify({"message": "Hello, guest!"})
```

---

## 🔄 **从其他框架迁移**

### **从 Flask-Login 迁移**

#### **Before (Flask-Login)**
```python
from flask_login import login_required, current_user

@app.route("/protected")
@login_required
def protected():
    return jsonify({"user_id": current_user.id})
```

#### **After (bento-security)**
```python
from bento_security.flask import require_authentication, get_current_user

@app.route("/protected")
@require_authentication
async def protected():
    user = get_current_user()
    return jsonify({"user_id": user.id})
```

### **从 Django Auth 迁移**

#### **Before (Django Auth)**
```python
from django.contrib.auth.decorators import login_required

@login_required
def protected(request):
    return JsonResponse({"user_id": request.user.id})
```

#### **After (bento-security)**
```python
from bento_security.django import require_authentication, get_current_user

@require_authentication
async def protected(request):
    user = get_current_user(request)
    return JsonResponse({"user_id": user.id})
```

---

## 🧪 **测试**

### **Django 测试**

```python
from django.test import TestCase, AsyncClient
from bento_security.providers.base import AuthProvider
from bento_security.models import CurrentUser

class MockAuthProvider(AuthProvider):
    async def get_current_user(self, request):
        return CurrentUser(
            id="test-user",
            username="test",
            permissions=["product:create"],
            roles=["user"]
        )
    
    async def get_current_tenant(self, request):
        return None
    
    async def get_user_permissions(self, user_id):
        return ["product:create"]

class MyTestCase(TestCase):
    async def test_protected_endpoint(self):
        client = AsyncClient()
        response = await client.get(
            '/protected/',
            headers={"Authorization": "Bearer test-token"}
        )
        self.assertEqual(response.status_code, 200)
```

### **Flask 测试**

```python
import pytest
from app import app

@pytest.fixture
def client():
    with app.test_client() as client:
        yield client

def test_protected_endpoint(client):
    response = client.get(
        '/protected',
        headers={"Authorization": "Bearer test-token"}
    )
    assert response.status_code == 200
```

---

## 🔧 **高级配置**

### **自定义错误处理**

#### **Django**
```python
# middleware.py
class CustomSecurityMiddleware(SecurityMiddleware):
    async def __call__(self, request, *args, **kwargs):
        try:
            return await super().__call__(request, *args, **kwargs)
        except AuthenticationError as e:
            return JsonResponse({"error": str(e)}, status=401)
```

#### **Flask**
```python
@app.errorhandler(401)
def custom_unauthorized(error):
    return jsonify({
        "error": "Unauthorized",
        "message": "Please provide valid credentials"
    }), 401
```

### **多租户支持**

```python
# Django
from bento_security.django import get_current_user

async def my_view(request):
    user = get_current_user(request)
    tenant_id = user.tenant_id
    
    # 基于租户过滤数据
    products = Product.objects.filter(tenant_id=tenant_id)
    return JsonResponse({"products": list(products.values())})

# Flask
from bento_security.flask import get_current_user

@app.route("/products")
@require_authentication
async def get_products():
    user = get_current_user()
    tenant_id = user.tenant_id
    
    # 基于租户过滤数据
    products = get_products_by_tenant(tenant_id)
    return jsonify({"products": products})
```

---

## 📊 **对比表**

| 功能 | Django | Flask | FastAPI |
|------|--------|-------|---------|
| 中间件 | ✅ SecurityMiddleware | ✅ add_security_middleware | ✅ add_security_middleware |
| 装饰器 | ✅ @require_authentication | ✅ @require_authentication | ✅ Depends |
| 权限检查 | ✅ @require_permission | ✅ @require_permission | ✅ Depends |
| 角色检查 | ✅ 手动 | ✅ @require_role | ✅ 手动 |
| 获取用户 | ✅ get_current_user(request) | ✅ get_current_user() | ✅ Depends |
| 异步支持 | ✅ 完全支持 | ✅ 完全支持 | ✅ 完全支持 |
| 测试支持 | ✅ Mock Provider | ✅ Mock Provider | ✅ Mock Provider |

---

## 🎉 **总结**

**bento-security 提供了统一的认证接口**，让你可以：

1. **✅ 框架无关**：Django、Flask、FastAPI 使用相同的核心逻辑
2. **✅ 统一 API**：相似的装饰器和函数名
3. **✅ 易于迁移**：从一个框架切换到另一个框架很简单
4. **✅ 可扩展**：支持 Logto、Auth0 等多种认证平台
5. **✅ 类型安全**：完整的类型提示支持
6. **✅ 易于测试**：Mock 友好的设计

**开始使用 Django/Flask + bento-security，享受企业级认证！** 🚀
