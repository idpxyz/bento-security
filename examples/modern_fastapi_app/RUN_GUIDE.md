# 🚀 运行指南 - Modern FastAPI App

## ✅ 快速开始

### **方式 1：使用启动脚本（推荐）**

```bash
cd /workspace/bento/bento-security/examples/modern_fastapi_app
uv run python run.py
```

### **方式 2：使用 uvicorn 直接运行**

```bash
cd /workspace/bento/bento-security/examples/modern_fastapi_app
uv run uvicorn app.main:app --reload --port 8000
```

### **方式 3：使用 FastAPI CLI**

```bash
cd /workspace/bento/bento-security/examples/modern_fastapi_app
uv run fastapi dev app/main.py
```

---

## 📝 详细步骤

### **1. 确认依赖已安装**

```bash
# 已安装的依赖
✅ fastapi
✅ uvicorn[standard]
✅ pydantic-settings
✅ python-dotenv
✅ bento-security (本地开发版本)
```

### **2. 配置环境变量**

查看 `.env` 文件（已创建）：

```bash
# 应用配置
APP_NAME="Modern FastAPI App"
DEBUG=true

# 认证平台
AUTH_PLATFORM=logto

# Logto 配置（示例）
LOGTO_ENDPOINT=https://demo.logto.app
LOGTO_APP_ID=demo-app-id
LOGTO_APP_SECRET=demo-app-secret
```

**⚠️ 注意**：这些是示例配置，实际使用需要替换为真实的 Logto 配置。

### **3. 启动应用**

```bash
uv run python run.py
```

你会看到：

```
INFO:     Will watch for changes in these directories: ['/workspace/bento/...']
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [xxxxx] using WatchFiles
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### **4. 访问应用**

- **API 文档**：http://localhost:8000/docs
- **ReDoc 文档**：http://localhost:8000/redoc
- **OpenAPI JSON**：http://localhost:8000/openapi.json

---

## 🧪 测试 API

### **1. 健康检查**

```bash
curl http://localhost:8000/
```

响应：
```json
{
  "status": "ok",
  "app": "Modern FastAPI App",
  "auth_platform": "logto"
}
```

### **2. 测试产品 API（无认证 - 会失败）**

```bash
curl http://localhost:8000/api/v1/products/
```

响应：
```json
{
  "detail": "Could not validate credentials"
}
```

这是正常的！因为需要认证。

### **3. 使用 M2M 认证测试**

```bash
# 使用 M2M 标志
curl -H "X-M2M-Auth: true" http://localhost:8000/api/v1/products/
```

### **4. 查看 API 文档**

打开浏览器访问：http://localhost:8000/docs

你会看到：
- ✅ 自动生成的 API 文档
- ✅ 可以直接测试 API
- ✅ 请求/响应模型说明

---

## 📁 项目结构

```
modern_fastapi_app/
├── app/
│   ├── __init__.py
│   ├── main.py                # ← FastAPI 应用入口
│   ├── config/
│   │   ├── settings.py        # ← 环境变量配置
│   │   └── auth.py            # ← 认证提供器配置
│   ├── core/
│   │   └── dependencies.py    # ← 全局依赖注入
│   ├── api/
│   │   ├── deps.py            # ← API 依赖（get_current_user）
│   │   └── v1/
│   │       └── products.py    # ← 业务路由
│   └── models/
├── .env                       # ← 环境变量（已创建）
├── requirements.txt           # ← Python 依赖
└── run.py                     # ← 启动脚本
```

---

## 🔧 开发模式

### **热重载**

应用以 `--reload` 模式运行，修改代码会自动重启：

```bash
# 修改代码
vim app/api/v1/products.py

# 保存后自动重载
# INFO:     Detected file change in 'app/api/v1/products.py', reloading...
```

### **调试模式**

设置环境变量启用调试：

```bash
DEBUG=true uv run python run.py
```

### **查看日志**

```bash
# 查看详细日志
uv run uvicorn app.main:app --reload --log-level debug
```

---

## 🎯 切换认证平台

### **从 Logto 切换到 Auth0**

编辑 `.env`：

```bash
# 修改这些配置
AUTH_PLATFORM=auth0
AUTH0_DOMAIN=your-tenant.auth0.com
AUTH0_CLIENT_ID=your-client-id
AUTH0_CLIENT_SECRET=your-client-secret
AUTH0_AUDIENCE=https://api.example.com
```

重启应用即可！**业务代码无需修改**。

---

## 🐛 常见问题

### **Q: 为什么 API 返回 401？**

A: 这是正常的！因为示例使用的是测试配置。要真正使用，需要：
1. 注册真实的 Logto 账号
2. 创建应用
3. 更新 `.env` 中的配置

### **Q: 如何获取真实的 token 进行测试？**

A: 有几种方式：

1. **使用 Logto 前端 SDK**（推荐）
2. **使用 M2M 认证**（服务间调用）
3. **手动获取 token**：
   ```bash
   curl -X POST https://your-app.logto.app/oidc/token \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "grant_type=client_credentials" \
     -d "client_id=your-id" \
     -d "client_secret=your-secret" \
     -d "resource=https://api.example.com"
   ```

### **Q: 如何添加新的 API 端点？**

A: 在 `app/api/v1/products.py` 中添加：

```python
@router.post("/products/{id}/publish")
async def publish_product(
    id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    _: Annotated[None, Depends(require_permission("product:publish"))],
):
    # 业务逻辑
    return {"id": id, "published": True}
```

保存后自动重载！

---

## 📚 下一步

1. ✅ **阅读代码**：了解各个文件的作用
2. ✅ **配置真实的 Logto**：替换示例配置
3. ✅ **添加业务逻辑**：在 `products.py` 中实现真实功能
4. ✅ **编写测试**：参考 `tests/` 目录
5. ✅ **部署到生产**：使用 Docker 或云平台

---

## 🚀 生产部署

```bash
# 使用 Gunicorn + Uvicorn workers
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

或使用 Docker：

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

**现在开始运行你的应用吧！** 🎉
