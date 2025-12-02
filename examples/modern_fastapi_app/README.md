# 现代 FastAPI 应用 - 使用 bento-security 的最佳实践

这是一个完整的示例项目，展示如何在新的 FastAPI 应用中使用 bento-security。

## 🏗️ 项目结构

```
modern_fastapi_app/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI 应用入口
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings.py         # 应用配置（环境变量）
│   │   └── auth.py             # 认证提供器配置
│   ├── core/
│   │   ├── __init__.py
│   │   └── dependencies.py     # 全局依赖注入
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py             # API 层依赖
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── products.py     # 业务路由
│   │       └── users.py
│   └── models/
│       ├── __init__.py
│       └── requests.py         # 请求/响应模型
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # 测试配置
│   └── test_api.py
├── .env.example
├── .env
└── requirements.txt
```

## 🚀 核心特点

1. **完全解耦**：业务代码不知道使用的是 Logto 还是 Auth0
2. **配置驱动**：通过环境变量切换认证平台
3. **类型安全**：完整的类型注解
4. **易于测试**：依赖注入让 Mock 变得简单
5. **生产就绪**：遵循 FastAPI 最佳实践

## 📝 使用方式

### 1. 安装依赖
```bash
pip install fastapi uvicorn bento-security
```

### 2. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件
```

### 3. 运行应用
```bash
uvicorn app.main:app --reload
```

### 4. 测试 API
```bash
# 用户认证请求
curl -H "Authorization: Bearer <user-token>" \
     http://localhost:8000/api/v1/products

# M2M 认证请求
curl -H "X-M2M-Auth: true" \
     http://localhost:8000/api/v1/products
```

## 🔑 关键设计决策

### 1. 分层架构
- **配置层**：决定使用哪个认证平台
- **依赖注入层**：提供抽象接口
- **业务层**：只依赖抽象

### 2. 单一职责
- `settings.py`：环境变量管理
- `auth.py`：认证提供器创建
- `dependencies.py`：依赖注入
- `deps.py`：API 特定的依赖

### 3. 开放封闭原则
- 新增认证平台：只修改 `auth.py`
- 业务逻辑：完全不需要修改

## 🎯 切换认证平台

只需修改 `.env` 文件：

```bash
# 使用 Logto
AUTH_PLATFORM=logto
LOGTO_ENDPOINT=https://your-app.logto.app
LOGTO_APP_ID=your-app-id
LOGTO_APP_SECRET=your-secret

# 切换到 Auth0（无需修改代码！）
AUTH_PLATFORM=auth0
AUTH0_DOMAIN=your-tenant.auth0.com
AUTH0_CLIENT_ID=your-client-id
AUTH0_CLIENT_SECRET=your-secret
AUTH0_AUDIENCE=https://api.example.com
```

## 📚 更多信息

查看各个文件了解详细实现。
