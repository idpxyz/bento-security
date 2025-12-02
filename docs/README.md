# 📚 Bento-Security 文档中心

欢迎使用 bento-security 文档！这里包含了完整的使用指南、架构设计和实现细节。

---

## 🚀 **快速开始**

### **新用户推荐阅读顺序**

1. **[README.md](../README.md)** - 项目概述和快速开始
2. **[用户指南 - Django & Flask](./guides/DJANGO_FLASK_GUIDE.md)** - Django 和 Flask 集成教程
3. **[用户指南 - 框架无关性](./guides/FRAMEWORK_INDEPENDENCE.md)** - 理解框架无关设计

---

## 📖 **文档分类**

### **📘 用户指南** (`guides/`)

面向应用开发者的使用文档。

| 文档 | 说明 | 适用人群 |
|------|------|----------|
| [Django & Flask 集成指南](./guides/DJANGO_FLASK_GUIDE.md) | Django 和 Flask 完整使用教程 | Django/Flask 开发者 |
| [框架无关性设计](./guides/FRAMEWORK_INDEPENDENCE.md) | 框架无关架构的理念和使用 | 所有开发者 |

**推荐场景**：
- ✅ 我想在 Django 项目中使用 bento-security
- ✅ 我想在 Flask 项目中使用 bento-security
- ✅ 我想理解为什么不强制依赖 FastAPI

---

### **🏗️ 架构文档** (`architecture/`)

面向架构师和高级开发者的设计文档。

| 文档 | 说明 | 适用人群 |
|------|------|----------|
| [架构改进提案](./architecture/ARCHITECTURE_IMPROVEMENT_PROPOSAL.md) | 框架无关性重构提案 | 架构师 |
| [重构指南](./architecture/REFACTORING_GUIDE.md) | 从强依赖到框架无关的重构过程 | 高级开发者 |

**推荐场景**：
- ✅ 我想了解 bento-security 的架构设计
- ✅ 我想学习如何实现框架无关的库
- ✅ 我想贡献代码，需要理解架构

---

### **🔧 实现细节** (`implementation/`)

面向维护者和贡献者的技术实现文档。

| 文档 | 说明 | 适用人群 |
|------|------|----------|
| [Django & Flask 实现](./implementation/DJANGO_FLASK_IMPLEMENTATION.md) | Django 和 Flask SDK 实现总结 | 贡献者 |
| [JWT 实现](./implementation/JWT_IMPLEMENTATION_SUMMARY.md) | JWT 认证实现细节 | 维护者 |
| [M2M 认证实现](./implementation/M2M_AUTHENTICATION_SUMMARY.md) | M2M 认证实现细节 | 维护者 |
| [优化计划](./implementation/OPTIMIZE_PLAN.md) | 未来优化和改进计划 | 核心团队 |

**推荐场景**：
- ✅ 我想贡献 Django/Flask SDK 的代码
- ✅ 我想了解 JWT 验证的具体实现
- ✅ 我想查看未来的开发计划

---

## 🎯 **按场景查找文档**

### **我想集成 bento-security**

1. 选择你的框架：
   - **FastAPI**: 查看 [README.md](../README.md) 快速开始
   - **Django**: 查看 [Django & Flask 集成指南](./guides/DJANGO_FLASK_GUIDE.md) - Django 部分
   - **Flask**: 查看 [Django & Flask 集成指南](./guides/DJANGO_FLASK_GUIDE.md) - Flask 部分

### **我想理解设计理念**

1. [框架无关性设计](./guides/FRAMEWORK_INDEPENDENCE.md) - 为什么这样设计
2. [架构改进提案](./architecture/ARCHITECTURE_IMPROVEMENT_PROPOSAL.md) - 设计决策

### **我想贡献代码**

1. [架构文档](./architecture/) - 了解整体架构
2. [实现细节](./implementation/) - 了解具体实现
3. [优化计划](./implementation/OPTIMIZE_PLAN.md) - 查看待实现功能

### **我遇到了问题**

1. 查看相关框架的使用指南
2. 查看 [实现细节文档](./implementation/) 了解内部工作原理
3. 提交 Issue 到 GitHub

---

## 📊 **文档完整性**

| 类别 | 文档数 | 完整度 | 状态 |
|------|--------|--------|------|
| 用户指南 | 2 | 100% | ✅ 完成 |
| 架构文档 | 2 | 100% | ✅ 完成 |
| 实现细节 | 4 | 100% | ✅ 完成 |
| **总计** | **8** | **100%** | ✅ **完成** |

---

## 🔗 **相关资源**

### **项目资源**
- [GitHub 仓库](https://github.com/idpxyz/bento-security)
- [PyPI 包](https://pypi.org/project/bento-security/)
- [问题追踪](https://github.com/idpxyz/bento-security/issues)

### **示例代码**
- [FastAPI 示例](../examples/modern_fastapi_app/)
- [Django 示例](../examples/django_example.py)
- [Flask 示例](../examples/flask_example.py)

### **测试**
- [单元测试](../tests/unit/)
- [集成测试](../tests/integration/)

---

## 💡 **文档贡献**

欢迎改进文档！请遵循以下原则：

1. **用户指南**：面向使用者，注重实用性和可读性
2. **架构文档**：面向架构师，注重设计理念和权衡
3. **实现细节**：面向贡献者，注重技术准确性

---

## 📝 **文档更新日志**

| 日期 | 更新内容 | 版本 |
|------|---------|------|
| 2024-12-03 | 重新组织文档结构，创建分类索引 | v0.1.0 |
| 2024-12-03 | 添加 Django & Flask 集成指南 | v0.1.0 |
| 2024-12-02 | 添加框架无关性设计文档 | v0.1.0 |
| 2024-12-02 | 初始文档创建 | v0.1.0 |

---

**有问题？查看对应的文档，或提交 Issue！** 🚀
