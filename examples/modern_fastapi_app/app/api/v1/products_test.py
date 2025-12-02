"""产品 API - 无认证版本（仅用于测试）."""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/test-products", tags=["test-products"])


class ProductResponse(BaseModel):
    """产品响应."""
    id: str
    name: str
    price: float
    description: str | None


@router.get("/")
async def list_products_no_auth() -> list[ProductResponse]:
    """获取产品列表（无认证 - 仅测试用）."""
    return [
        ProductResponse(
            id="1",
            name="测试产品 1",
            price=99.99,
            description="这是一个测试产品",
        ),
        ProductResponse(
            id="2",
            name="测试产品 2",
            price=199.99,
            description="另一个测试产品",
        ),
    ]


@router.get("/{product_id}")
async def get_product_no_auth(product_id: str) -> ProductResponse:
    """获取单个产品（无认证 - 仅测试用）."""
    return ProductResponse(
        id=product_id,
        name=f"产品 {product_id}",
        price=99.99,
        description="测试产品详情",
    )
