# 📂 Bento-Security 项目结构

清晰的目录组织，便于开发和维护。

---

## 🌳 **目录树**

```
bento-security/
├── 📄 README.md                    # 项目主页
├── 📄 PROJECT_STRUCTURE.md         # 本文档
├── 📄 LICENSE                      # MIT 许可证
├── 📄 pyproject.toml               # 项目配置
├── 📄 pytest.ini                   # 测试配置
│
├── 📁 bento_security/              # 核心库代码
│   ├── __init__.py                 # 包导出（主要 API）
│   ├── decorators.py               # 安全装饰器（主要 API）
│   │
│   ├── core/                       # 核心功能（框架无关）
│   │   ├── __init__.py
│   │   ├── abstractions.py        # RequestLike, URLLike 接口
│   │   ├── context.py             # SecurityContext
│   │   └── models.py              # CurrentUser, CurrentTenant
│   │
│   ├── integrations/               # 框架集成
│   │   ├── __init__.py
│   │   ├── fastapi.py             # FastAPI 中间件和依赖
│   │   ├── django.py              # Django 中间件和装饰器
│   │   └── flask.py               # Flask 中间件和装饰器
│   │
│   └── providers/                  # 认证提供器
│       ├── __init__.py
│       ├── base.py                # AuthProvider 基类
│       ├── logto.py               # Logto 集成
│       ├── auth0.py               # Auth0 集成
│       └── m2m.py                 # M2M 认证 Mixin
│
├── 📁 docs/                        # 文档中心
│   ├── README.md                   # 文档索引
│   ├── guides/                     # 用户指南
│   │   ├── DJANGO_FLASK_GUIDE.md  # Django/Flask 教程
│   │   └── FRAMEWORK_INDEPENDENCE.md # 框架无关设计
│   ├── architecture/               # 架构文档
│   │   ├── ARCHITECTURE_IMPROVEMENT_PROPOSAL.md
│   │   └── REFACTORING_GUIDE.md
│   └── implementation/             # 实现细节
│       ├── DJANGO_FLASK_IMPLEMENTATION.md
│       ├── JWT_IMPLEMENTATION_SUMMARY.md
│       ├── M2M_AUTHENTICATION_SUMMARY.md
│       └── OPTIMIZE_PLAN.md
│
├── 📁 examples/                    # 示例代码
│   ├── README.md                   # 示例索引
│   ├── flask_example.py            # Flask 示例（可运行）
│   ├── django_example.py           # Django 示例
│   ├── modern_fastapi_app/         # FastAPI 完整示例
│   │   ├── README.md
│   │   ├── QUICKSTART.md
│   │   ├── run.py                  # 启动脚本
│   │   ├── get_token.py            # Token 获取工具
│   │   ├── app/                    # 应用代码
│   │   └── tests/                  # 测试代码
│   ├── architecture_comparison.md  # 架构对比
│   ├── dependency_injection_example.py
│   ├── simple_single_platform_app.py
│   ├── improved_auth_architecture.py
│   └── example_usage.py
│
└── 📁 tests/                       # 测试套件
    ├── conftest.py                 # Pytest 配置
    ├── unit/                       # 单元测试
    │   ├── test_context.py
    │   ├── test_models.py
    │   └── test_decorators.py
    └── integration/                # 集成测试
        ├── test_providers.py
        ├── test_jwt_verification.py
        ├── test_m2m_authentication.py
        └── test_fastapi_middleware.py
```

---

## 📚 **目录说明**

### **📦 核心库** (`bento_security/`)

**职责**：提供框架无关的认证和授权功能

#### **结构说明**

```
bento_security/
├── __init__.py              # 主要 API 导出
├── decorators.py            # 主要 API（安全装饰器）
│
├── core/                    # 核心功能（框架无关）
│   ├── abstractions.py      # 抽象接口
│   ├── context.py           # 上下文管理
│   └── models.py            # 数据模型
│
├── integrations/            # 框架集成
│   ├── fastapi.py           # FastAPI 支持
│   ├── django.py            # Django 支持
│   └── flask.py             # Flask 支持
│
└── providers/               # 认证提供器
    ├── base.py              # 基类和接口
    ├── logto.py             # Logto 实现
    ├── auth0.py             # Auth0 实现
    └── m2m.py               # M2M 混入
```

#### **模块职责**

| 模块 | 职责 | 关键类/函数 |
|------|------|------------|
| **core/** | 框架无关的核心功能 | |
| `abstractions.py` | HTTP 请求抽象接口 | `RequestLike`, `URLLike` |
| `context.py` | 线程安全的上下文管理 | `SecurityContext` |
| `models.py` | 安全模型定义 | `CurrentUser`, `CurrentTenant` |
| **integrations/** | 框架特定的集成 | |
| `fastapi.py` | FastAPI 中间件 | `add_security_middleware` |
| `django.py` | Django 中间件 | `SecurityMiddleware` |
| `flask.py` | Flask 中间件 | `add_security_middleware` |
| **providers/** | 认证平台集成 | |
| `base.py` | 认证提供器接口 | `AuthProvider` |
| `logto.py` | Logto 认证 | `LogtoAuthProvider` |
| `auth0.py` | Auth0 认证 | `Auth0AuthProvider` |
| `m2m.py` | M2M 认证逻辑 | `M2MAuthMixin` |
| **根目录** | 主要 API | |
| `decorators.py` | CQRS Handler 安全装饰器 | `@secured_command_handler` |

**设计原则**：
- ✅ **清晰分层**：core（核心）→ integrations（集成）→ providers（提供器）
- ✅ **框架无关**：核心逻辑在 `core/`，与框架解耦
- ✅ **懒加载**：框架集成按需导入，避免强依赖
- ✅ **类型安全**：完整的类型提示支持

---

### **📖 文档** (`docs/`)

**职责**：提供完整的文档支持

#### **分类结构**

```
docs/
├── README.md                 # 文档中心首页
├── guides/                   # 面向用户
│   └── 使用教程、最佳实践
├── architecture/             # 面向架构师
│   └── 设计原理、架构决策
└── implementation/           # 面向贡献者
    └── 实现细节、技术文档
```

**使用建议**：
- **新用户**: 从 `guides/` 开始
- **架构师**: 查看 `architecture/`
- **贡献者**: 阅读 `implementation/`

---

### **💻 示例** (`examples/`)

**职责**：提供可运行的示例代码

#### **示例分类**

| 类型 | 文件/目录 | 可运行 | 用途 |
|------|----------|--------|------|
| 完整应用 | `modern_fastapi_app/` | ✅ | FastAPI 学习 |
| 完整应用 | `flask_example.py` | ✅ | Flask 学习 |
| 代码片段 | `django_example.py` | ❌ | Django 参考 |
| 架构示例 | `architecture_comparison.md` | N/A | 设计学习 |

**推荐顺序**：
1. 运行 `flask_example.py` 快速体验
2. 查看 `modern_fastapi_app/` 学习完整项目
3. 参考 `django_example.py` 集成到你的项目

---

### **🧪 测试** (`tests/`)

**职责**：保证代码质量和正确性

#### **测试组织**

```
tests/
├── conftest.py          # 共享 fixtures
├── unit/                # 单元测试（快速）
│   ├── test_context.py       # 上下文测试
│   ├── test_models.py        # 模型测试
│   └── test_decorators.py    # 装饰器测试
└── integration/         # 集成测试（慢）
    ├── test_providers.py           # 提供器测试
    ├── test_jwt_verification.py    # JWT 测试
    ├── test_m2m_authentication.py  # M2M 测试
    └── test_fastapi_middleware.py  # 中间件测试
```

**运行测试**：
```bash
# 所有测试
pytest

# 仅单元测试
pytest tests/unit

# 仅集成测试
pytest tests/integration

# 带覆盖率
pytest --cov=bento_security
```

---

## 🔍 **快速查找**

### **我想找使用文档**
→ `docs/guides/` 或 `docs/README.md`

### **我想看示例代码**
→ `examples/` 或 `examples/README.md`

### **我想了解架构**
→ `docs/architecture/`

### **我想贡献代码**
→ `docs/implementation/` + `tests/`

### **我想运行测试**
→ `tests/` + `pytest`

---

## 📊 **项目统计**

| 类别 | 数量 | 说明 |
|------|------|------|
| **核心代码** | 12 个文件 | `bento_security/` |
| **文档** | 8 个文件 | `docs/` |
| **示例** | 7 个文件/目录 | `examples/` |
| **测试** | 11 个文件 | `tests/` |
| **总计** | **38 个文件** | - |

---

## 🎯 **设计原则**

### **1. 清晰的分层**
```
核心代码 (bento_security/)
    ↓ 使用
文档 (docs/)
    ↓ 演示
示例 (examples/)
    ↓ 验证
测试 (tests/)
```

### **2. 易于导航**
- ✅ 每个目录有 README
- ✅ 主 README 有导航链接
- ✅ 文档有索引和分类

### **3. 自解释性**
- ✅ 文件名清晰表达用途
- ✅ 目录结构符合直觉
- ✅ 文档完整覆盖

---

## 🔧 **维护指南**

### **添加新文件时**

1. **代码**: 放到 `bento_security/` 合适位置
2. **文档**: 根据受众放到 `docs/guides|architecture|implementation/`
3. **示例**: 放到 `examples/` 并更新 README
4. **测试**: 放到 `tests/unit/` 或 `tests/integration/`

### **更新文档时**

1. 确保对应的 README 索引已更新
2. 检查主 README 的导航链接
3. 更新相关的示例代码

### **删除文件时**

1. 检查是否有其他文件引用
2. 更新所有相关的 README
3. 更新导航链接

---

## 📝 **更新日志**

| 日期 | 更改 |
|------|------|
| 2024-12-03 | 重新组织目录结构，创建清晰分类 |
| 2024-12-03 | 添加 Django 和 Flask 集成 |
| 2024-12-02 | 初始项目结构 |

---

**清晰的结构 = 高效的开发！** 🚀
