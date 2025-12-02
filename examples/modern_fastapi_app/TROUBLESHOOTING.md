# 🔧 故障排查指南

## ❌ 错误：`Could not validate credentials`

### **原因分析**

你看到这个错误是因为：

```bash
curl http://localhost:8000/api/v1/products/
# ❌ 没有提供 Authorization header
```

API 端点需要认证，但请求中**没有 token**，所以返回 401。

---

## ✅ **解决方案**

### **快速测试：使用无认证端点**

```bash
# 测试应用是否正常运行
curl http://localhost:8000/api/v1/test-products/
```

**预期结果**：返回 200 和产品列表

---

### **获取真实 Token**

#### **1. 检查 Logto 应用类型**

你的 Logto 配置：
- Endpoint: `https://x2lq0r.logto.app`
- App ID: `58w8uizxewztmklfx4rkx`

**重要**：应用类型必须是 **Machine-to-Machine (M2M)**

登录 Logto 控制台检查：
1. 访问：https://x2lq0r.logto.app/console
2. 找到应用：`58w8uizxewztmklfx4rkx`
3. 确认类型是：**Machine-to-Machine**

如果不是 M2M 类型：
- ❌ 无法使用 `client_credentials` grant
- ❌ 会收到 `invalid_redirect_uri` 错误
- ✅ 需要创建新的 M2M 应用

#### **2. 创建 M2M 应用（如果需要）**

在 Logto 控制台：
1. **Applications** → **Create Application**
2. 选择：**Machine-to-Machine**
3. 填写名称：`Modern FastAPI App - M2M`
4. 保存后获取：
   - App ID
   - App Secret
5. 在 **API Resources** 中配置资源标识符
6. 更新 `.env` 配置

#### **3. 手动测试 M2M Token**

```bash
# 替换为你的真实配置
curl -X POST https://x2lq0r.logto.app/oidc/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials" \
  -d "client_id=58w8uizxewztmklfx4rkx" \
  -d "client_secret=MvPi0hpJ1kUhsCdcFWWvKLMRxlNvP02c" \
  -d "resource=https://api.example.com"
```

**如果成功**：
```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 3600,
  "token_type": "Bearer"
}
```

**如果失败**：检查应用类型和资源配置。

#### **4. 使用 Token 调用 API**

```bash
# 1. 获取 token
TOKEN=$(curl -s -X POST https://x2lq0r.logto.app/oidc/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials" \
  -d "client_id=58w8uizxewztmklfx4rkx" \
  -d "client_secret=MvPi0hpJ1kUhsCdcFWWvKLMRxlNvP02c" \
  -d "resource=https://api.example.com" | jq -r '.access_token')

# 2. 使用 token 调用 API
curl -H "Authorization: Bearer $TOKEN" \
     http://localhost:8000/api/v1/products/
```

---

## 🎯 **快速验证步骤**

### **Step 1: 测试应用运行正常**

```bash
curl http://localhost:8000/
# ✅ 应该返回: {"status": "ok", ...}
```

### **Step 2: 测试无认证端点**

```bash
curl http://localhost:8000/api/v1/test-products/
# ✅ 应该返回产品列表
```

### **Step 3: 测试需认证端点（预期失败）**

```bash
curl http://localhost:8000/api/v1/products/
# ✅ 应该返回 401（这是正确的！）
```

### **Step 4: 使用 M2M 认证头**

```bash
# bento-security 支持通过 header 传递 M2M 凭据
curl -H "X-Client-ID: 58w8uizxewztmklfx4rkx" \
     -H "X-Client-Secret: MvPi0hpJ1kUhsCdcFWWvKLMRxlNvP02c" \
     http://localhost:8000/api/v1/products/
```

**注意**：这需要你的 Logto 应用是 M2M 类型。

---

## 🐛 **常见问题**

### **Q: 为什么 `get_token.py` 返回 400？**

A: 你的 Logto 应用可能不是 M2M 类型。错误信息：
```
invalid_redirect_uri: redirect_uris must contain members
```

这说明应用被配置为需要 `redirect_uri` 的类型（如 SPA 或 Web App），而不是 M2M。

**解决方案**：创建新的 M2M 应用。

### **Q: 如何确认应用类型？**

A: 在 Logto 控制台查看应用详情：
- **Machine-to-Machine** ✅ - 可以使用 client_credentials
- **Single Page App** ❌ - 需要用户登录，有 redirect_uri
- **Traditional Web** ❌ - 需要用户登录，有 redirect_uri

### **Q: 我只想测试业务逻辑，不想配置认证怎么办？**

A: 使用测试端点：
```bash
# 这些端点不需要认证
curl http://localhost:8000/api/v1/test-products/
curl http://localhost:8000/api/v1/test-products/123
```

或者查看代码示例：
- `app/api/v1/products.py` - 需要认证的端点
- `app/api/v1/products_test.py` - 无需认证的测试端点

---

## 📚 **下一步**

### **如果 Logto 应用是 M2M 类型**
1. ✅ 运行 `uv run python get_token.py` 获取 token
2. ✅ 使用 token 调用 API

### **如果 Logto 应用不是 M2M 类型**
1. ✅ 在 Logto 控制台创建新的 M2M 应用
2. ✅ 更新 `.env` 配置
3. ✅ 重启应用

### **如果只想测试应用逻辑**
1. ✅ 使用 `/api/v1/test-products/` 端点
2. ✅ 或临时移除认证要求

---

## 🎉 **成功标志**

当一切配置正确时，你应该能：

```bash
# 1. 获取 token
uv run python get_token.py

# 2. 使用 token 调用 API（复制脚本输出的命令）
curl -H "Authorization: Bearer <token>" http://localhost:8000/api/v1/products/

# 3. 收到 200 响应
# ✅ {"products": [...]}
```
