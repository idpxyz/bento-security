"""产品管理 API - 展示业务代码如何使用认证."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from pydantic import BaseModel

from app.api.deps import get_current_user, require_permission
from bento_security import CurrentUser

# 安全配置（用于 Swagger UI 显示）
security = HTTPBearer(
    scheme_name="JWT", description="JWT Bearer token from Logto M2M authentication"
)

router = APIRouter(
    prefix="/products",
    tags=["products"],
    dependencies=[Depends(security)],  # 为整个路由添加安全依赖
)


# ========== 请求/响应模型 ==========


class ProductCreate(BaseModel):
    """创建产品请求."""

    name: str
    price: float
    description: str | None = None


class ProductResponse(BaseModel):
    """产品响应."""

    id: str
    name: str
    price: float
    description: str | None
    created_by: str
    tenant_id: str | None


# ========== API 端点 ==========


@router.get("/")
async def list_products(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> list[ProductResponse]:
    """获取产品列表.

    这个端点展示了基本的认证使用：
    - 需要用户认证（通过 get_current_user）
    - 不需要特定权限
    - 支持用户 token 和 M2M 认证

    注意：业务代码完全不知道使用的是 Logto 还是 Auth0！
    """
    # 模拟业务逻辑
    return [
        ProductResponse(
            id="1",
            name="Product 1",
            price=99.99,
            description="Description",
            created_by=current_user.username,
            tenant_id=current_user.tenant_id,
        )
    ]


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_product(
    product: ProductCreate,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    _: Annotated[None, Depends(require_permission("product:create"))],
) -> ProductResponse:
    """创建新产品.

    这个端点展示了权限检查：
    - 需要用户认证
    - 需要 "product:create" 权限
    - 使用组合依赖（认证 + 权限）

    Args:
        product: 产品数据
        current_user: 当前用户（自动注入）
        _: 权限检查（自动执行）

    Returns:
        创建的产品信息
    """
    # 权限已经在依赖中检查过了
    # 这里只需要实现业务逻辑

    # 模拟创建产品
    return ProductResponse(
        id="new-product-id",
        name=product.name,
        price=product.price,
        description=product.description,
        created_by=current_user.username,
        tenant_id=current_user.tenant_id,
    )


@router.get("/{product_id}")
async def get_product(
    product_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> ProductResponse:
    """获取单个产品详情.

    展示基本的资源访问控制。
    """
    # 模拟获取产品
    return ProductResponse(
        id=product_id,
        name="Product",
        price=99.99,
        description="Description",
        created_by=current_user.username,
        tenant_id=current_user.tenant_id,
    )


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    _: Annotated[None, Depends(require_permission("product:delete"))],
):
    """删除产品.

    展示需要特殊权限的操作。
    """
    # 检查权限
    if not current_user.has_permission("product:delete"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No permission to delete products",
        )

    # 模拟删除
    return None


# ========== 关键点 ==========

"""
1. **完全解耦**：
   - 这个文件不知道使用的是 Logto 还是 Auth0
   - 只依赖抽象的 CurrentUser
   - 认证逻辑在依赖注入层处理

2. **类型安全**：
   - 完整的类型注解
   - IDE 自动补全
   - 编译时类型检查

3. **易于测试**：
   - Mock get_current_user 即可测试
   - 不需要真实的认证服务

4. **清晰的职责**：
   - 路由只关心业务逻辑
   - 认证在依赖中处理
   - 权限检查可复用
"""
