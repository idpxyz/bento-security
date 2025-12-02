#!/usr/bin/env python3
"""
Bento Security 使用示例

这个示例展示了如何使用 bento-security 来保护 CQRS Handler。
"""

import asyncio
from dataclasses import dataclass
from typing import Any

# 导入 bento-security 组件
from bento_security import (
    CurrentUser,
    PermissionDeniedError,
    SecurityContext,
    UnauthorizedError,
    secured_command_handler,
    secured_query_handler,
)


# 模拟 CQRS 基类（总是使用模拟版本以避免UoW依赖）
# 注意：在真实项目中，这些会从 bento.application.cqrs 导入
class CommandHandler:
    def __init__(self, uow: Any = None):
        self.uow = uow

    async def execute(self, command):
        return await self.handle(command)

    async def handle(self, command):
        raise NotImplementedError


class QueryHandler:
    def __init__(self, uow: Any = None):
        self.uow = uow

    async def execute(self, query):
        return await self.handle(query)

    async def handle(self, query):
        raise NotImplementedError


# 定义命令和查询
@dataclass
class CreateProductCommand:
    name: str
    price: float


@dataclass
class GetProductQuery:
    product_id: str


@dataclass
class ProductDTO:
    id: str
    name: str
    price: float


# 使用安全装饰器保护 Handler
@secured_command_handler(permissions=["Products.Create"], audit=True)
class CreateProductHandler(CommandHandler):
    """创建产品的命令处理器 - 需要 Products.Create 权限"""

    async def handle(self, command: CreateProductCommand):
        # 框架自动处理了认证和权限检查
        current_user = SecurityContext.current_user()

        print(f"🎯 用户 {current_user.username} 正在创建产品: {command.name}")
        print(f"✅ 权限检查通过: {current_user.permissions}")

        # 模拟业务逻辑
        product_id = f"prod-{hash(command.name) % 10000}"

        return product_id


@secured_query_handler(permissions=["Products.Read"])
class GetProductHandler(QueryHandler):
    """获取产品的查询处理器 - 需要 Products.Read 权限"""

    async def handle(self, query: GetProductQuery):
        current_user = SecurityContext.current_user()

        print(f"🔍 用户 {current_user.username} 正在查询产品: {query.product_id}")

        # 模拟查询逻辑
        return ProductDTO(id=query.product_id, name="示例产品", price=99.99)


async def demo_authorized_user():
    """演示：授权用户的正常操作"""
    print("\n" + "=" * 60)
    print("🟢 演示：授权用户访问")
    print("=" * 60)

    # 设置有权限的用户
    authorized_user = CurrentUser(
        id="user-123",
        username="alice",
        email="alice@example.com",
        permissions=["Products.Create", "Products.Read"],
        roles=["user"],
    )

    SecurityContext.set_current_user(authorized_user)

    try:
        # 测试创建产品（有权限）
        create_handler = CreateProductHandler(uow=None)  # Mock UoW
        command = CreateProductCommand(name="iPhone 15", price=999.99)
        product_id = await create_handler.execute(command)
        print(f"✅ 产品创建成功，ID: {product_id}")

        # 测试查询产品（有权限）
        query_handler = GetProductHandler(uow=None)  # Mock UoW
        query = GetProductQuery(product_id=product_id)
        product = await query_handler.execute(query)
        print(f"✅ 产品查询成功: {product.name} - ${product.price}")

    except (UnauthorizedError, PermissionDeniedError) as e:
        print(f"❌ 安全错误: {e}")
    finally:
        SecurityContext.clear_context()


async def demo_unauthorized_user():
    """演示：未授权用户的访问被拒绝"""
    print("\n" + "=" * 60)
    print("🔴 演示：未授权用户访问被拒绝")
    print("=" * 60)

    # 设置没有权限的用户
    unauthorized_user = CurrentUser(
        id="user-456",
        username="bob",
        email="bob@example.com",
        permissions=["Products.Read"],  # 只有读权限，没有创建权限
        roles=["viewer"],
    )

    SecurityContext.set_current_user(unauthorized_user)

    try:
        # 尝试创建产品（没有权限）
        create_handler = CreateProductHandler(uow=None)  # Mock UoW
        command = CreateProductCommand(name="iPad Pro", price=1299.99)
        await create_handler.execute(command)
        print("❌ 这行不应该被执行到")

    except PermissionDeniedError as e:
        print(f"✅ 权限检查生效: {e}")

    try:
        # 查询产品（有权限）
        query_handler = GetProductHandler(uow=None)  # Mock UoW
        query = GetProductQuery(product_id="prod-1234")
        product = await query_handler.execute(query)
        print(f"✅ 查询成功: {product.name}")

    except (UnauthorizedError, PermissionDeniedError) as e:
        print(f"❌ 意外的权限错误: {e}")
    finally:
        SecurityContext.clear_context()


async def demo_no_authentication():
    """演示：未认证用户的访问被拒绝"""
    print("\n" + "=" * 60)
    print("🚫 演示：未认证用户访问被拒绝")
    print("=" * 60)

    # 确保没有设置用户（未认证状态）
    SecurityContext.clear_context()

    try:
        create_handler = CreateProductHandler(uow=None)  # Mock UoW
        command = CreateProductCommand(name="MacBook Pro", price=2499.99)
        await create_handler.execute(command)
        print("❌ 这行不应该被执行到")

    except UnauthorizedError as e:
        print(f"✅ 认证检查生效: {e}")


async def main():
    """运行所有演示"""
    print("🚀 Bento Security 演示开始")
    print("这个演示展示了如何使用安全装饰器保护 CQRS Handler")

    await demo_authorized_user()
    await demo_unauthorized_user()
    await demo_no_authentication()

    print("\n" + "=" * 60)
    print("🎉 演示完成！")
    print("=" * 60)
    print("\n🔑 核心优势:")
    print("  • 装饰器自动处理认证和权限检查")
    print("  • 业务代码只需关注业务逻辑")
    print("  • 统一的安全上下文管理")
    print("  • 与 CQRS 模式完美集成")


if __name__ == "__main__":
    asyncio.run(main())
