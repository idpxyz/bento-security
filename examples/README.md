# 📚 Bento-Security 示例代码

这里包含了 bento-security 在不同框架中的完整示例代码。

---

## 🚀 **快速开始**

### **选择你的框架**

| 框架 | 示例文件/目录 | 说明 |
|------|--------------|------|
| **FastAPI** | [modern_fastapi_app/](./modern_fastapi_app/) | 完整的 FastAPI 应用示例（可运行） |
| **Django** | [django_example.py](./django_example.py) | Django 集成示例代码 |
| **Flask** | [flask_example.py](./flask_example.py) | Flask 应用示例（可运行） |

---

## 📦 **示例分类**

### **1. 完整应用示例** (推荐)

#### **FastAPI - Modern FastAPI App** ⭐
📁 **目录**: `modern_fastapi_app/`

**特点**：
- ✅ 完整的可运行应用
- ✅ JWT + M2M 认证
- ✅ Swagger UI 集成
- ✅ 权限和角色控制
- ✅ 完整的错误处理
- ✅ 包含测试代码

**运行**：
```bash
cd modern_fastapi_app
uv run python run.py
```

**文档**：
- [README.md](./modern_fastapi_app/README.md) - 项目概述
- [QUICKSTART.md](./modern_fastapi_app/QUICKSTART.md) - 快速开始
- [LOGTO_SETUP.md](./modern_fastapi_app/LOGTO_SETUP.md) - Logto 配置
- [TROUBLESHOOTING.md](./modern_fastapi_app/TROUBLESHOOTING.md) - 故障排除

---

#### **Flask - Flask Example App** ⭐
📄 **文件**: `flask_example.py`

**特点**：
- ✅ 完整的可运行应用
- ✅ 7 个示例端点
- ✅ 认证、权限、角色装饰器
- ✅ 错误处理

**运行**：
```bash
python flask_example.py
```

**访问**：http://localhost:5000

---

### **2. 代码片段示例**

#### **Django 示例**
📄 **文件**: `django_example.py`

**内容**：
- Settings 配置
- Views 示例
- URLs 配置
- 测试示例

**用途**：参考代码，复制到你的 Django 项目

---

### **3. 架构和设计示例**

#### **依赖注入示例**
📄 **文件**: `dependency_injection_example.py`

**内容**：
- FastAPI 依赖注入模式
- Handler 工厂函数
- 统一的 DI 配置

---

#### **单平台简化示例**
📄 **文件**: `simple_single_platform_app.py`

**内容**：
- 简化的单平台应用
- 最小化配置
- 适合学习

---

#### **架构对比**
📄 **文件**: `architecture_comparison.md`

**内容**：
- 不同架构模式的对比
- 设计决策说明

---

#### **改进的认证架构**
📄 **文件**: `improved_auth_architecture.py`

**内容**：
- 框架无关的认证架构
- 适配器模式实现
- 最佳实践

---

#### **基础用法示例**
📄 **文件**: `example_usage.py`

**内容**：
- 基础的使用示例
- API 调用示例

---

## 🎯 **按场景选择示例**

### **我想快速体验**
→ 运行 [Flask 示例](./flask_example.py)（最简单）

### **我想看完整的 FastAPI 项目**
→ 查看 [modern_fastapi_app/](./modern_fastapi_app/)

### **我想在 Django 中使用**
→ 参考 [django_example.py](./django_example.py)

### **我想学习依赖注入**
→ 查看 [dependency_injection_example.py](./dependency_injection_example.py)

### **我想了解架构设计**
→ 查看 [architecture_comparison.md](./architecture_comparison.md)

---

## 📊 **示例统计**

| 类型 | 数量 | 状态 |
|------|------|------|
| 完整应用 | 2 | ✅ 可运行 |
| 代码片段 | 1 | ✅ 完成 |
| 架构示例 | 4 | ✅ 完成 |
| **总计** | **7** | ✅ **完成** |

---

## 🛠️ **运行要求**

### **FastAPI 示例**
```bash
pip install bento-security[fastapi]
```

### **Django 示例**
```bash
pip install bento-security[django]
```

### **Flask 示例**
```bash
pip install bento-security[flask]
```

---

## 💡 **贡献示例**

欢迎贡献新的示例！请确保：

1. ✅ 代码可以运行
2. ✅ 包含必要的注释
3. ✅ 提供 README 说明
4. ✅ 遵循项目代码风格

---

## 📝 **更新日志**

| 日期 | 更新内容 |
|------|---------|
| 2024-12-03 | 添加 Django 和 Flask 示例 |
| 2024-12-02 | 创建 modern_fastapi_app 完整示例 |
| 2024-12-01 | 初始示例创建 |

---

**从示例开始，快速掌握 bento-security！** 🚀
