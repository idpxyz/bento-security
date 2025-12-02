# 🔧 认证测试指南

## 📋 两种测试模式

### **模式 1：启用认证（生产模式）** ✅ **推荐**

**配置**：`.env` 中不设置 `DISABLE_AUTH` 或设置为 `false`
```bash
# .env
DISABLE_AUTH=false  # 或者不写这行
```

**行为**：
- ✅ 所有 `/api/v1/products/*` 端点需要真实认证
- ✅ 返回 401 如果没有有效 token
- ✅ 符合生产环境

**测试方式**：
```bash
# ❌ 无认证 - 返回 401
curl http://localhost:8000/api/v1/products/

# ✅ 使用测试端点 - 返回 200
curl http://localhost:8000/api/v1/test-products/

# ✅ 获取真实 token（如果 M2M 配置正确）
uv run python get_token.py
curl -H "Authorization: Bearer <token>" http://localhost:8000/api/v1/products/
```

### **模式 2：禁用认证（开发测试）** ⚠️ **仅测试用**

**配置**：`.env` 中设置
```bash
# .env
DISABLE_AUTH=true
```

**行为**：
- ✅ 所有端点自动通过认证
- ✅ 使用测试用户：`test-user`，具有所有权限
- ⚠️ **仅开发环境！不要用于生产**

**测试方式**：
```bash
# ✅ 直接访问，无需 token
curl http://localhost:8000/api/v1/products/

# 返回：
# {
#   "products": [...],
#   "user": "test-user",
#   "auth_disabled": true
# }
```

---

## 🎯 使用示例

### **切换到禁用认证模式**

1. **编辑 `.env` 文件**：
   ```bash
   # 在 .env 末尾添加
   DISABLE_AUTH=true
   ```

2. **重启应用**：
   ```bash
   # Ctrl+C 停止应用，然后重新启动
   uv run python run.py
   ```

3. **测试**：
   ```bash
   # 现在可以直接访问，无需 token ✅
   curl http://localhost:8000/api/v1/products/
   ```

### **测试用户信息**

当 `DISABLE_AUTH=true` 时，所有请求使用的测试用户：

```json
{
  "id": "test-user",
  "username": "test-user",
  "email": "test@example.com",
  "permissions": [
    "product:read",
    "product:create", 
    "product:update",
    "product:delete"
  ],
  "roles": ["admin"],
  "metadata": {
    "auth_disabled": true,
    "environment": "development"
  }
}
```

**具有所有权限**，可以访问任何需要权限的端点。

---

## 📊 对比

| 模式 | 配置 | 适用场景 | API 访问 | 用户信息 |
|------|------|---------|---------|---------|
| **启用认证** | `DISABLE_AUTH=false` | 生产/正式测试 | 需要 token | 真实用户 |
| **禁用认证** | `DISABLE_AUTH=true` | 开发/快速测试 | 直接访问 | 测试用户 |

---

## ⚠️ **重要警告**

### **不要在生产环境禁用认证！**

- ❌ **安全风险**：任何人都能访问所有 API
- ❌ **数据泄露**：没有权限控制
- ❌ **审计问题**：无法追踪用户操作

### **建议的使用场景**

✅ **适合禁用认证**：
- 本地开发测试
- 快速验证业务逻辑
- 前端集成测试（Mock 用户）
- 性能测试（避免认证开销）

❌ **不适合禁用认证**：
- 生产环境
- 预生产环境
- 安全测试
- 真实用户数据

---

## 🔄 **切换流程**

### **开发 → 生产**
1. 修改 `.env`：`DISABLE_AUTH=false`
2. 配置真实的 Logto/Auth0 凭据
3. 重启应用
4. 使用真实 token 测试

### **生产 → 开发**
1. 修改 `.env`：`DISABLE_AUTH=true`
2. 重启应用
3. 直接访问 API（无需 token）

---

## 🧪 **测试脚本**

创建一个快速测试脚本：

```bash
#!/bin/bash
# test_auth_modes.sh

echo "🔍 测试认证模式..."

# 测试需要认证的端点
echo "测试 /api/v1/products/ ..."
response=$(curl -s -w "%{http_code}" http://localhost:8000/api/v1/products/)
echo "响应码: ${response: -3}"

# 测试无需认证的端点
echo "测试 /api/v1/test-products/ ..."
response=$(curl -s -w "%{http_code}" http://localhost:8000/api/v1/test-products/)
echo "响应码: ${response: -3}"

if [ "${response: -3}" == "200" ]; then
    echo "✅ 应用运行正常"
else
    echo "❌ 应用可能有问题"
fi
```

使用方法：
```bash
chmod +x test_auth_modes.sh
./test_auth_modes.sh
```

---

## 📝 **总结**

- **默认模式**：认证启用，安全第一 ✅
- **开发模式**：可以临时禁用认证，提高开发效率 ⚡
- **清晰配置**：通过环境变量简单切换 🔧
- **测试友好**：两种模式都有对应的测试端点 🧪

**推荐**：平时开发用禁用模式，提交前测试认证模式！🚀
