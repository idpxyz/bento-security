"""API 测试示例."""

from fastapi import status


def test_list_products(client):
    """测试获取产品列表（需要认证）."""
    response = client.get("/api/v1/products/")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)


def test_create_product_with_permission(client):
    """测试创建产品（有权限）."""
    product_data = {
        "name": "Test Product",
        "price": 99.99,
        "description": "Test Description",
    }

    response = client.post("/api/v1/products/", json=product_data)

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == "Test Product"
    assert data["price"] == 99.99
    assert data["created_by"] == "test-user"


def test_create_product_without_permission(client_without_permissions):
    """测试创建产品（无权限）."""
    product_data = {
        "name": "Test Product",
        "price": 99.99,
    }

    response = client_without_permissions.post(
        "/api/v1/products/",
        json=product_data
    )

    # 应该返回 403 Forbidden
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert "Permission denied" in response.json()["detail"]


def test_get_product(client):
    """测试获取单个产品."""
    response = client.get("/api/v1/products/test-id")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == "test-id"


def test_delete_product_with_permission(client):
    """测试删除产品（有权限）."""
    response = client.delete("/api/v1/products/test-id")

    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_delete_product_without_permission(client_without_permissions):
    """测试删除产品（无权限）."""
    response = client_without_permissions.delete("/api/v1/products/test-id")

    # 应该返回 403 Forbidden
    assert response.status_code == status.HTTP_403_FORBIDDEN


# ========== 测试关键点 ==========

"""
1. **易于测试**：
   - 使用 Mock AuthProvider，不需要真实的 Logto/Auth0
   - 通过 dependency_overrides 替换依赖
   - 可以轻松测试不同的权限场景

2. **完全解耦**：
   - 测试代码不知道使用的是哪个认证平台
   - 只需要 Mock CurrentUser 对象
   - 可以测试各种认证和权限场景

3. **类型安全**：
   - 测试数据有明确的类型
   - IDE 自动补全
   - 编译时检查

4. **清晰的场景覆盖**：
   - 有权限的场景
   - 无权限的场景
   - 认证失败的场景（可以添加）
"""
