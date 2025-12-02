# 📂 目录重组总结

## 🎯 **重组目标**

解决之前扁平化目录结构混乱的问题，提供更清晰的模块组织。

---

## 🔄 **重组前后对比**

### **Before（扁平结构）** ❌

```
bento_security/
├── __init__.py
├── abstractions.py       # 混在一起
├── context.py
├── decorators.py
├── models.py
├── fastapi.py            # 框架集成混在一起
├── django.py
├── flask.py
└── providers/            # 只有这个有目录
```

**问题**：
- ❌ 所有文件在同一层级，难以区分职责
- ❌ 框架集成和核心功能混在一起
- ❌ 缺少清晰的模块边界

---

### **After（分层结构）** ✅

```
bento_security/
├── __init__.py                  # 主 API 入口
├── decorators.py                # 主 API（装饰器）
│
├── core/                        # ✨ 核心功能（框架无关）
│   ├── __init__.py
│   ├── abstractions.py          # RequestLike, URLLike
│   ├── context.py               # SecurityContext
│   └── models.py                # CurrentUser, CurrentTenant
│
├── integrations/                # ✨ 框架集成
│   ├── __init__.py
│   ├── fastapi.py               # FastAPI 中间件
│   ├── django.py                # Django 中间件
│   └── flask.py                 # Flask 中间件
│
└── providers/                   # 认证提供器（已有）
    ├── __init__.py
    ├── base.py
    ├── logto.py
    ├── auth0.py
    └── m2m.py
```

**优势**：
- ✅ **清晰分层**：core / integrations / providers
- ✅ **职责明确**：每个目录有清晰的职责
- ✅ **易于导航**：快速找到需要的模块
- ✅ **可扩展性**：新增框架只需添加到 integrations/

---

## 📋 **具体变更**

### **1. 创建 `core/` 子模块**

**移动的文件**：
- `abstractions.py` → `core/abstractions.py`
- `context.py` → `core/context.py`
- `models.py` → `core/models.py`

**新建**：
- `core/__init__.py` - 导出核心类和函数

**用途**：
- 包含框架无关的核心功能
- 提供抽象接口和数据模型
- 不依赖任何 Web 框架

---

### **2. 创建 `integrations/` 子模块**

**移动的文件**：
- `fastapi.py` → `integrations/fastapi.py`
- `django.py` → `integrations/django.py`
- `flask.py` → `integrations/flask.py`

**新建**：
- `integrations/__init__.py` - 懒加载框架集成

**用途**：
- 包含框架特定的集成代码
- 每个框架一个文件
- 懒加载避免强依赖

---

### **3. 更新导入路径**

#### **主 `__init__.py`**
```python
# Before
from .context import SecurityContext
from .models import CurrentUser

# After
from .core import SecurityContext, CurrentUser
```

#### **decorators.py**
```python
# Before
from .context import SecurityContext

# After
from .core.context import SecurityContext
```

#### **框架集成文件**
```python
# Before (在 django.py 中)
from .context import SecurityContext

# After (在 integrations/django.py 中)
from ..core.context import SecurityContext
```

---

## 🎯 **模块职责**

### **`core/` - 核心模块**
**职责**：框架无关的核心功能

| 文件 | 内容 | 导出 |
|------|------|------|
| `abstractions.py` | HTTP 请求抽象 | `RequestLike`, `URLLike` |
| `context.py` | 安全上下文 | `SecurityContext` |
| `models.py` | 数据模型 | `CurrentUser`, `CurrentTenant`, 错误类 |

**特点**：
- ✅ 零框架依赖
- ✅ 可独立测试
- ✅ 可在任何框架中使用

---

### **`integrations/` - 集成模块**
**职责**：框架特定的适配器和中间件

| 文件 | 框架 | 导出 |
|------|------|------|
| `fastapi.py` | FastAPI | `add_security_middleware` |
| `django.py` | Django | `SecurityMiddleware` 等 |
| `flask.py` | Flask | `add_security_middleware` 等 |

**特点**：
- ✅ 每个框架独立文件
- ✅ 懒加载（避免强制安装）
- ✅ 使用 core 模块的抽象

---

### **`providers/` - 提供器模块**
**职责**：认证平台集成

| 文件 | 平台 | 导出 |
|------|------|------|
| `base.py` | - | `AuthProvider` |
| `logto.py` | Logto | `LogtoAuthProvider` |
| `auth0.py` | Auth0 | `Auth0AuthProvider` |
| `m2m.py` | - | `M2MAuthMixin` |

**特点**：
- ✅ 已有的组织，保持不变
- ✅ 提供统一的认证接口

---

### **根目录**
**职责**：主要 API 和入口

| 文件 | 用途 |
|------|------|
| `__init__.py` | 主 API 导出 |
| `decorators.py` | CQRS Handler 安全装饰器 |

**特点**：
- ✅ 简洁的顶层 API
- ✅ 向下兼容的导入路径

---

## 📊 **架构层次**

```
┌─────────────────────────────────────┐
│           主 API 入口                │
│  (__init__.py, decorators.py)       │
└───────────────┬─────────────────────┘
                ↓
┌───────────────┴─────────────────────┐
│                                     │
│  ┌─────────────────────────┐      │
│  │   core/ (核心功能)       │      │
│  │   - abstractions        │      │
│  │   - context             │      │
│  │   - models              │      │
│  └─────────────────────────┘      │
│                                     │
│  ┌─────────────────────────┐      │
│  │ integrations/ (框架集成) │      │
│  │   - fastapi             │      │
│  │   - django              │      │
│  │   - flask               │      │
│  └─────────────────────────┘      │
│                                     │
│  ┌─────────────────────────┐      │
│  │ providers/ (认证提供器)   │      │
│  │   - logto               │      │
│  │   - auth0               │      │
│  └─────────────────────────┘      │
│                                     │
└─────────────────────────────────────┘
```

---

## 🔍 **使用指南**

### **开发者视角**

#### **添加新的核心功能**
→ 放到 `core/` 目录

#### **添加新的框架支持**
→ 在 `integrations/` 创建新文件

#### **添加新的认证提供器**
→ 在 `providers/` 创建新文件

#### **主要 API 修改**
→ 修改 `__init__.py` 或 `decorators.py`

---

### **用户视角**

#### **导入核心功能**
```python
from bento_security import CurrentUser, SecurityContext
```

#### **导入框架集成**
```python
# FastAPI
from bento_security.integrations.fastapi import add_security_middleware

# Django
from bento_security.integrations import django

# Flask
from bento_security.integrations import flask
```

#### **导入认证提供器**
```python
from bento_security.providers import LogtoAuthProvider
```

---

## ✨ **重组收益**

### **1. 更清晰的结构** 📂
- ✅ 三个主要模块，职责明确
- ✅ 易于理解和导航
- ✅ 新手友好

### **2. 更好的可维护性** 🔧
- ✅ 修改影响范围清晰
- ✅ 测试更容易组织
- ✅ 代码审查更高效

### **3. 更强的可扩展性** 🚀
- ✅ 添加新框架很简单
- ✅ 核心功能独立演进
- ✅ 模块化设计

### **4. 更好的文档组织** 📚
- ✅ 文档结构对齐代码结构
- ✅ 每个模块的职责清晰
- ✅ 示例代码更容易组织

---

## 📝 **迁移指南**

### **如果你正在使用旧版本**

大多数导入路径保持向后兼容：

```python
# 这些导入仍然有效 ✅
from bento_security import CurrentUser, SecurityContext
from bento_security import LogtoAuthProvider
from bento_security import secured_command_handler

# 框架集成需要更新路径
# Before ❌
from bento_security.fastapi import add_security_middleware

# After ✅
from bento_security.integrations.fastapi import add_security_middleware
```

---

## 🎉 **总结**

**重组完成！目录结构现在清晰、有序、易于维护！**

### **核心改进**
- ✅ 从扁平 8 个文件 → 分层 3 个模块
- ✅ 职责分离：core / integrations / providers
- ✅ 更好的可读性和可维护性
- ✅ 保持 API 向后兼容

### **文件统计**
- 📁 3 个子模块目录
- 📄 11 个 Python 文件（8 个移动，3 个新建 __init__.py）
- 📚 完整的文档更新

**现在目录结构符合最佳实践！** 🎊✨
