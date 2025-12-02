"""简化版本：如果你只用一个固定的认证平台（类似 Outline）."""

from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request

from bento_security import CurrentUser
from bento_security.providers.logto import LogtoAuthProvider

# ============================================================
# 1. 简单配置：直接创建 Provider（类似 Outline 的配置）
# ============================================================

# 方式 1: 环境变量
import os

auth_provider = LogtoAuthProvider(
    endpoint=os.getenv("LOGTO_ENDPOINT", "https://your-app.logto.app"),
    app_id=os.getenv("LOGTO_APP_ID", "your-app-id"),
    app_secret=os.getenv("LOGTO_APP_SECRET"),  # 可选，M2M 支持
    resource_indicator=os.getenv("LOGTO_RESOURCE"),
)

# 方式 2: 直接硬编码（不推荐，但最简单）
# auth_provider = LogtoAuthProvider(
#     endpoint="https://your-app.logto.app",
#     app_id="your-app-id",
#     app_secret="your-secret",
# )


# ============================================================
# 2. 简单依赖：直接使用 Provider
# ============================================================

async def get_current_user(request: Request) -> CurrentUser:
    """获取当前用户（简化版）."""
    user = await auth_provider.get_current_user(request)
    if not user:
        raise HTTPException(401, "Unauthorized")
    return user


# ============================================================
# 3. 业务代码：和复杂版本一样简洁！
# ============================================================

app = FastAPI()


@app.get("/api/products")
async def list_products(
    current_user: Annotated[CurrentUser, Depends(get_current_user)]
):
    """获取产品列表."""
    return {
        "products": [...],
        "user": current_user.username,
    }


@app.post("/api/products")
async def create_product(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    product_data: dict,
):
    """创建产品."""
    # 检查权限
    if not current_user.has_permission("product:create"):
        raise HTTPException(403, "No permission")

    # 业务逻辑...
    return {"created_by": current_user.username}


# ============================================================
# 对比：Outline vs 简化版 vs 完整版
# ============================================================

"""
┌──────────────────────────────────────────────────────────────┐
│ 1. Outline 方式（最终应用，固定平台）                          │
├──────────────────────────────────────────────────────────────┤
│ 配置：环境变量直接配置 OIDC 端点                               │
│ 优点：最简单                                                  │
│ 缺点：集成在应用内部，不可复用                                 │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│ 2. 简化版（本文件，固定使用 bento-security + Logto）          │
├──────────────────────────────────────────────────────────────┤
│ 配置：环境变量 + 直接创建 LogtoAuthProvider                   │
│ 优点：                                                        │
│   ✅ 简单直接（类似 Outline）                                │
│   ✅ 使用 bento-security 的统一接口                          │
│   ✅ 支持 M2M 认证（开箱即用）                               │
│   ✅ 可测试（Mock CurrentUser）                              │
│ 缺点：                                                        │
│   ⚠️ 切换平台需要修改代码（但通常不需要切换）                 │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│ 3. 完整版（modern_fastapi_app，多平台支持）                   │
├──────────────────────────────────────────────────────────────┤
│ 配置：环境变量 + 配置层 + 依赖注入                            │
│ 优点：                                                        │
│   ✅ 支持多个认证平台（Logto/Auth0/Keycloak...）            │
│   ✅ 切换平台只需改环境变量                                  │
│   ✅ 多租户支持（不同租户不同平台）                           │
│   ✅ 完全解耦（业务代码不知道平台）                           │
│   ✅ 易于测试（Mock Provider）                               │
│ 适用场景：                                                    │
│   🎯 企业级应用（可能需要支持多平台）                         │
│   🎯 SaaS 应用（多租户）                                     │
│   🎯 需要灵活切换认证方案                                    │
└──────────────────────────────────────────────────────────────┘

选择建议：
-----------

如果你的应用：
  ✅ 只用一个固定的认证平台（如只用 Logto）
  ✅ 不需要切换平台
  ✅ 不需要多租户支持
  
  → 使用【简化版】即可！（本文件）

如果你的应用：
  ✅ 可能需要支持多个认证平台
  ✅ 需要多租户（不同租户不同认证）
  ✅ 需要最大的灵活性
  
  → 使用【完整版】！（modern_fastapi_app）

"""

# ============================================================
# 环境变量配置示例（类似 Outline）
# ============================================================

"""
# .env 文件
LOGTO_ENDPOINT=https://your-app.logto.app
LOGTO_APP_ID=your-app-id
LOGTO_APP_SECRET=your-app-secret  # 可选，启用 M2M
LOGTO_RESOURCE=https://api.example.com  # 可选

# 就这么简单！类似 Outline 的配置方式
"""

# ============================================================
# 总结：为什么 Outline 看起来更简单？
# ============================================================

"""
1. **Outline 是最终应用**，只需要连接到一个认证服务
   - 配置 OIDC 端点
   - 直接集成认证逻辑到应用

2. **我们提供的是框架/库**，需要支持多种场景
   - 支持多个认证平台
   - 提供统一接口
   - 可测试、可扩展

3. **但如果你只用一个平台**，我们也可以很简单（本文件）
   - 配置环境变量（类似 Outline）
   - 创建一个 Provider
   - 使用依赖注入

区别：
  Outline:  直接集成 → 简单但不可复用
  简化版:   使用框架 + 固定平台 → 简单 + 可复用
  完整版:   使用框架 + 多平台抽象 → 灵活 + 企业级

选择取决于你的需求！
"""
