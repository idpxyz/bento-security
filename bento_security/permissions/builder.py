"""权限构建器 - 动态构建类型安全的权限字符串."""

from typing import Any

from .definitions import Actions, PermissionFormats, Resources


class PermissionBuilder:
    """权限构建器 - 提供类型安全的权限字符串构建."""

    def __init__(self, format_template: str = PermissionFormats.STANDARD):
        """初始化权限构建器.

        Args:
            format_template: 权限格式模板，默认为标准格式
        """
        self.format_template = format_template

    def build(self, resource: Resources | str, action: Actions | str, **kwargs: Any) -> str:
        """构建权限字符串.

        Args:
            resource: 资源类型
            action: 动作类型
            **kwargs: 额外的格式化参数（如 namespace, domain 等）

        Returns:
            格式化的权限字符串

        Example:
            builder = PermissionBuilder()
            perm = builder.build(Resources.PRODUCT, Actions.CREATE)  # "product:create"

            # 带命名空间
            builder = PermissionBuilder(PermissionFormats.NAMESPACED)
            perm = builder.build(Resources.PRODUCT, Actions.CREATE, namespace="catalog")  # "catalog.product:create"
        """
        # 确保资源和动作是字符串值
        resource_str = resource.value if isinstance(resource, Resources) else resource
        action_str = action.value if isinstance(action, Actions) else action

        # 构建基础参数
        params = {
            'resource': resource_str,
            'action': action_str,
            **kwargs
        }

        return self.format_template.format(**params)

    def for_resource(self, resource: Resources | str) -> 'ResourcePermissionBuilder':
        """为特定资源创建权限构建器.

        Args:
            resource: 资源类型

        Returns:
            资源权限构建器

        Example:
            builder = PermissionBuilder()
            product_perms = builder.for_resource(Resources.PRODUCT)
            create_perm = product_perms.create()  # "product:create"
            read_perm = product_perms.read()      # "product:read"
        """
        return ResourcePermissionBuilder(self, resource)


class ResourcePermissionBuilder:
    """资源权限构建器 - 为特定资源提供便捷的权限构建方法."""

    def __init__(self, builder: PermissionBuilder, resource: Resources | str):
        """初始化资源权限构建器.

        Args:
            builder: 权限构建器实例
            resource: 资源类型
        """
        self.builder = builder
        self.resource = resource

    def create(self, **kwargs: Any) -> str:
        """构建创建权限."""
        return self.builder.build(self.resource, Actions.CREATE, **kwargs)

    def read(self, **kwargs: Any) -> str:
        """构建读取权限."""
        return self.builder.build(self.resource, Actions.READ, **kwargs)

    def update(self, **kwargs: Any) -> str:
        """构建更新权限."""
        return self.builder.build(self.resource, Actions.UPDATE, **kwargs)

    def delete(self, **kwargs: Any) -> str:
        """构建删除权限."""
        return self.builder.build(self.resource, Actions.DELETE, **kwargs)

    def manage(self, **kwargs: Any) -> str:
        """构建管理权限."""
        return self.builder.build(self.resource, Actions.MANAGE, **kwargs)

    def admin(self, **kwargs: Any) -> str:
        """构建管理员权限."""
        return self.builder.build(self.resource, Actions.ADMIN, **kwargs)

    def action(self, action: Actions | str, **kwargs: Any) -> str:
        """构建自定义动作权限.

        Args:
            action: 动作类型
            **kwargs: 额外参数

        Returns:
            权限字符串
        """
        return self.builder.build(self.resource, action, **kwargs)

    def all_crud(self, **kwargs: Any) -> list[str]:
        """构建所有CRUD权限.

        Returns:
            CRUD权限列表
        """
        return [
            self.create(**kwargs),
            self.read(**kwargs),
            self.update(**kwargs),
            self.delete(**kwargs),
        ]


# === 便捷函数 ===

def build_permission(resource: Resources | str, action: Actions | str, **kwargs: Any) -> str:
    """快速构建权限字符串.

    Args:
        resource: 资源类型
        action: 动作类型
        **kwargs: 额外参数

    Returns:
        权限字符串

    Example:
        perm = build_permission(Resources.PRODUCT, Actions.CREATE)  # "product:create"
    """
    builder = PermissionBuilder()
    return builder.build(resource, action, **kwargs)


def build_namespaced_permission(
    namespace: str,
    resource: Resources | str,
    action: Actions | str
) -> str:
    """构建命名空间权限.

    Args:
        namespace: 命名空间
        resource: 资源类型
        action: 动作类型

    Returns:
        命名空间权限字符串

    Example:
        perm = build_namespaced_permission("catalog", Resources.PRODUCT, Actions.CREATE)  # "catalog.product:create"
    """
    builder = PermissionBuilder(PermissionFormats.NAMESPACED)
    return builder.build(resource, action, namespace=namespace)


def build_hierarchical_permission(
    domain: str,
    resource: Resources | str,
    action: Actions | str
) -> str:
    """构建层级权限.

    Args:
        domain: 领域
        resource: 资源类型
        action: 动作类型

    Returns:
        层级权限字符串

    Example:
        perm = build_hierarchical_permission("ecommerce", Resources.PRODUCT, Actions.CREATE)  # "ecommerce/product:create"
    """
    builder = PermissionBuilder(PermissionFormats.HIERARCHICAL)
    return builder.build(resource, action, domain=domain)
