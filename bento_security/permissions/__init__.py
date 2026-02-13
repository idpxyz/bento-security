"""权限管理 - 统一的权限定义和管理."""

from .builder import PermissionBuilder
from .definitions import Actions, Resources
from .registry import PermissionRegistry, register_permissions

__all__ = [
    "PermissionRegistry",
    "register_permissions",
    "Actions",
    "Resources",
    "PermissionBuilder"
]
