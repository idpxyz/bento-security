"""示例：如何在实际应用中使用认证提供器（依赖注入模式）"""

from typing import Annotated

from fastapi import Depends, FastAPI, Request

from bento_security import CurrentUser
from bento_security.providers.base import AuthProvider

# ============================================================
# 1. 配置层：决定使用哪个认证平台（环境变量、配置文件）
# ============================================================


def create_auth_provider() -> AuthProvider:
    """根据配置创建认证提供器.

    业务代码不需要知道这个函数的存在！
    它只在应用启动时被调用一次。
    """
    import os

    auth_platform = os.getenv("AUTH_PLATFORM", "logto")  # 从环境变量读取

    if auth_platform == "logto":
        from bento_security.providers.logto import LogtoAuthProvider

        return LogtoAuthProvider(
            endpoint=os.getenv("LOGTO_ENDPOINT"),
            app_id=os.getenv("LOGTO_APP_ID"),
            app_secret=os.getenv("LOGTO_APP_SECRET"),
        )
    elif auth_platform == "auth0":
        from bento_security.providers.auth0 import Auth0AuthProvider

        return Auth0AuthProvider(
            domain=os.getenv("AUTH0_DOMAIN"),
            client_id=os.getenv("AUTH0_CLIENT_ID"),
            client_secret=os.getenv("AUTH0_CLIENT_SECRET"),
            audience=os.getenv("AUTH0_AUDIENCE"),
        )
    else:
        raise ValueError(f"Unsupported auth platform: {auth_platform}")


# ============================================================
# 2. 依赖注入层：提供认证提供器实例
# ============================================================

# 全局单例（在应用启动时创建一次）
_auth_provider: AuthProvider | None = None


def get_auth_provider() -> AuthProvider:
    """FastAPI 依赖：获取认证提供器.

    业务代码通过这个依赖获取 provider，不需要知道具体类型。
    """
    global _auth_provider
    if _auth_provider is None:
        _auth_provider = create_auth_provider()
    return _auth_provider


async def get_current_user(
    request: Request,
    auth_provider: Annotated[AuthProvider, Depends(get_auth_provider)],
) -> CurrentUser:
    """FastAPI 依赖：获取当前用户.

    这个函数也只依赖抽象接口 AuthProvider！
    """
    user = await auth_provider.get_current_user(request)
    if not user:
        from fastapi import HTTPException

        raise HTTPException(status_code=401, detail="Unauthorized")
    return user


# ============================================================
# 3. 业务层：完全不关心认证平台
# ============================================================

app = FastAPI()


@app.post("/api/products")
async def create_product(
    # ✅ 只依赖抽象的 CurrentUser，不关心认证平台
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    product_data: dict,
):
    """业务代码示例：创建产品.

    这个函数完全不知道使用的是 Logto 还是 Auth0！
    甚至不知道 AuthProvider 的存在！
    """
    # 业务逻辑只关心用户信息
    if not current_user.has_permission("product:create"):
        from fastapi import HTTPException

        raise HTTPException(status_code=403, detail="No permission")

    # ... 创建产品的业务逻辑
    return {
        "message": "Product created",
        "created_by": current_user.username,
        "tenant_id": current_user.tenant_id,
    }


@app.get("/api/me")
async def get_my_info(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
):
    """获取当前用户信息.

    同样，完全不关心认证平台！
    """
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "permissions": current_user.permissions,
        "roles": current_user.roles,
    }


# ============================================================
# 4. 测试层：轻松 Mock
# ============================================================


class MockAuthProvider(AuthProvider):
    """测试用的 Mock Provider.

    因为业务代码只依赖抽象接口，所以可以轻松替换！
    """

    async def get_current_user(self, request: Request) -> CurrentUser | None:
        # 返回测试用户
        return CurrentUser(
            id="test-user-id",
            username="test-user",
            email="test@example.com",
            permissions=["product:create", "product:read"],
            roles=["admin"],
        )

    async def get_current_tenant(self, request: Request):
        return None

    async def get_user_permissions(self, user_id: str):
        return []


# 在测试中使用 Mock
def test_create_product():
    """测试示例：使用 Mock Provider"""
    global _auth_provider

    # 替换为 Mock（不需要真实的 Logto/Auth0 连接）
    _auth_provider = MockAuthProvider()

    # 测试业务逻辑...
    # 业务代码完全不需要修改！


# ============================================================
# 5. 配置示例：切换认证平台只需改环境变量
# ============================================================

"""
# 使用 Logto
export AUTH_PLATFORM=logto
export LOGTO_ENDPOINT=https://your-app.logto.app
export LOGTO_APP_ID=your-app-id
export LOGTO_APP_SECRET=your-secret

# 切换到 Auth0（业务代码不需要任何修改！）
export AUTH_PLATFORM=auth0
export AUTH0_DOMAIN=your-tenant.auth0.com
export AUTH0_CLIENT_ID=your-client-id
export AUTH0_CLIENT_SECRET=your-secret
export AUTH0_AUDIENCE=https://api.example.com
"""

# ============================================================
# 总结：分层架构的威力
# ============================================================

"""
配置层（create_auth_provider）
    ↓ 提供具体实现
依赖注入层（get_auth_provider）
    ↓ 注入抽象接口
业务层（FastAPI routes）
    ↓ 只依赖抽象
领域层（CurrentUser, permissions）

✅ 优势：
1. 业务代码与认证平台解耦
2. 切换平台不需要修改业务代码
3. 易于测试（Mock Provider）
4. 符合 SOLID 原则
5. 可以根据租户动态选择不同的认证平台
"""
