"""权限注册表 - 集中管理应用中的所有权限定义."""

from typing import Any


class PermissionRegistry:
    """权限注册表 - 应用级的权限管理中心.

    这个注册表维护了应用中所有的权限定义，
    确保权限的一致性和可追踪性。
    """

    def __init__(self):
        """初始化权限注册表."""
        self._permissions: dict[str, dict[str, Any]] = {}
        self._groups: dict[str, list[str]] = {}
        self._resources: set[str] = set()
        self._actions: set[str] = set()

    def register_permission(
        self,
        permission: str,
        description: str = "",
        resource: str = "",
        action: str = "",
        context: str = "",
        **metadata: Any
    ) -> None:
        """注册单个权限.

        Args:
            permission: 权限字符串
            description: 权限描述
            resource: 关联的资源
            action: 关联的动作
            context: 业务上下文
            **metadata: 额外的元数据
        """
        self._permissions[permission] = {
            "permission": permission,
            "description": description,
            "resource": resource,
            "action": action,
            "context": context,
            **metadata
        }

        if resource:
            self._resources.add(resource)
        if action:
            self._actions.add(action)

    def register_group(self, group_name: str, permissions: list[str]) -> None:
        """注册权限组.

        Args:
            group_name: 组名称
            permissions: 权限列表
        """
        self._groups[group_name] = permissions

    def get_permission(self, permission: str) -> dict[str, Any] | None:
        """获取权限信息.

        Args:
            permission: 权限字符串

        Returns:
            权限信息字典，如果不存在则返回 None
        """
        return self._permissions.get(permission)

    def get_group(self, group_name: str) -> list[str] | None:
        """获取权限组.

        Args:
            group_name: 组名称

        Returns:
            权限列表，如果不存在则返回 None
        """
        return self._groups.get(group_name)

    def list_permissions(self, resource: str = "", action: str = "") -> list[dict[str, Any]]:
        """列出权限.

        Args:
            resource: 按资源过滤
            action: 按动作过滤

        Returns:
            权限列表
        """
        result = []
        for perm_info in self._permissions.values():
            if resource and perm_info.get("resource") != resource:
                continue
            if action and perm_info.get("action") != action:
                continue
            result.append(perm_info)
        return result

    def list_resources(self) -> list[str]:
        """列出所有资源."""
        return sorted(self._resources)

    def list_actions(self) -> list[str]:
        """列出所有动作."""
        return sorted(self._actions)

    def list_groups(self) -> dict[str, list[str]]:
        """列出所有权限组."""
        return self._groups.copy()

    def validate_permission(self, permission: str) -> bool:
        """验证权限是否存在.

        Args:
            permission: 权限字符串

        Returns:
            True 如果权限存在
        """
        return permission in self._permissions

    def validate_permissions(self, permissions: list[str]) -> dict[str, bool]:
        """批量验证权限.

        Args:
            permissions: 权限列表

        Returns:
            权限验证结果字典
        """
        return {perm: self.validate_permission(perm) for perm in permissions}

    def get_stats(self) -> dict[str, int]:
        """获取注册表统计信息.

        Returns:
            统计信息字典
        """
        return {
            "total_permissions": len(self._permissions),
            "total_groups": len(self._groups),
            "total_resources": len(self._resources),
            "total_actions": len(self._actions),
        }


# === 全局注册表实例 ===

_global_registry = PermissionRegistry()


def get_registry() -> PermissionRegistry:
    """获取全局权限注册表."""
    return _global_registry


def register_permissions(permissions: dict[str, dict[str, Any]]) -> None:
    """批量注册权限.

    Args:
        permissions: 权限定义字典

    Example:
        register_permissions({
            "product:create": {
                "description": "创建产品",
                "resource": "product",
                "action": "create",
                "context": "catalog"
            },
            "product:read": {
                "description": "查看产品",
                "resource": "product",
                "action": "read",
                "context": "catalog"
            }
        })
    """
    registry = get_registry()
    for permission, info in permissions.items():
        registry.register_permission(permission, **info)


def register_permission_group(group_name: str, permissions: list[str]) -> None:
    """注册权限组.

    Args:
        group_name: 组名称
        permissions: 权限列表
    """
    registry = get_registry()
    registry.register_group(group_name, permissions)
