# 🔧 Logto M2M 配置指南

## ❌ 当前错误

```json
{
  "error": "invalid_target",
  "error_description": "resource indicator is missing, or unknown"
}
```

**原因**：Logto 应用中没有配置 API 资源 `https://api.example.com`

---

## ✅ 解决方案

### **Step 1：登录 Logto 控制台**

访问：https://x2lq0r.logto.app/console

### **Step 2：创建 API 资源**

1. **点击左侧菜单：API Resources**
2. **点击 "Create API resource"**
3. **填写信息**：
   - **Name**: `Modern FastAPI App API`
   - **Identifier**: `https://api.example.com`  ⭐ **必须完全匹配 .env 中的值**
   - **Description**: `API for Modern FastAPI App`

4. **点击 "Create"**

### **Step 3：配置应用权限**

1. **回到 Applications**
2. **找到你的应用**：`qozdxjj88c25xdzixedir`
3. **进入应用详情**
4. **Machine-to-machine** 标签页
5. **在 "API resources" 部分**：
   - 找到刚创建的 `Modern FastAPI App API`
   - **启用** 这个资源
   - 选择需要的 scopes（或全选）

6. **保存配置**

### **Step 4：验证配置**

运行测试脚本：
```bash
uv run python get_token.py
```

**预期结果**：
```
✅ Token 获取成功！
ACCESS TOKEN:
eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## 🎯 **完整配置检查清单**

### ✅ 应用配置
- [x] 应用类型：**Machine-to-Machine** (M2M)
- [x] Client ID：`qozdxjj88c25xdzixedir`
- [x] Client Secret：已配置

### ✅ API 资源配置
- [ ] API Resource Name：`Modern FastAPI App API`
- [ ] API Resource Identifier：`https://api.example.com`
- [ ] 应用已授权访问此资源

### ✅ 环境变量配置
- [x] `LOGTO_ENDPOINT=https://x2lq0r.logto.app`
- [x] `LOGTO_APP_ID=qozdxjj88c25xdzixedir`
- [x] `LOGTO_APP_SECRET=c4RA0pfxrRXqcQAdunkZjyciVQcbzQmm`
- [x] `LOGTO_RESOURCE=https://api.example.com`

---

## 🔄 **替代方案：使用简单资源**

如果创建 API 资源有问题，可以尝试：

### **方案 1：使用默认资源**
```bash
# .env 中修改
LOGTO_RESOURCE=  # 留空，使用默认
```

### **方案 2：使用应用 ID 作为资源**
```bash
# .env 中修改
LOGTO_RESOURCE=qozdxjj88c25xdzixedir
```

### **方案 3：临时禁用认证测试**
```bash
# .env 中添加
DISABLE_AUTH=true
```

---

## 🧪 **测试流程**

### **1. 修复应用启动**
```bash
# 应该不再报错
uv run python run.py
```

### **2. 测试 M2M Token 获取**
```bash
# 配置 API 资源后测试
uv run python get_token.py
```

### **3. 使用 Token 调用 API**
```bash
# 复制输出的 curl 命令
curl -H "Authorization: Bearer <token>" http://localhost:8000/api/v1/products/
```

---

## 📝 **常见错误**

| 错误 | 原因 | 解决方案 |
|------|------|---------|
| `invalid_target` | 没有 API 资源 | 创建匹配的 API 资源 |
| `invalid_client` | 应用类型错误 | 确保是 M2M 应用 |
| `access_denied` | 应用未授权 | 在应用中启用 API 资源 |
| `invalid_scope` | Scope 配置错误 | 检查应用的 scope 设置 |

---

## 🎉 **成功标志**

当一切配置正确时：

1. ✅ 应用正常启动（无 Pydantic 错误）
2. ✅ `get_token.py` 返回有效 token
3. ✅ 使用 token 可以访问 `/api/v1/products/`
4. ✅ 返回真实的产品数据和用户信息

**配置正确后，你就能体验完整的 M2M 认证流程了！** 🚀
