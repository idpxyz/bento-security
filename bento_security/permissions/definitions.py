"""权限定义 - DDD 统一语言的权限字典."""

from enum import Enum
from typing import Final


class Actions(str, Enum):
    """标准动作枚举 - 跨所有资源的统一动作语言.

    这些动作构成了权限系统的 Ubiquitous Language，
    应该在整个组织内保持一致。
    """

    # === 基础 CRUD 动作 ===
    CREATE = "create"  # 创建资源
    READ = "read"  # 读取/查看资源
    UPDATE = "update"  # 更新资源
    DELETE = "delete"  # 删除资源

    # === 管理动作 ===
    MANAGE = "manage"  # 完全管理权限（包含所有CRUD）
    ADMIN = "admin"  # 管理员级别权限

    # === 业务动作 ===
    APPROVE = "approve"  # 审批/批准
    REJECT = "reject"  # 拒绝
    CANCEL = "cancel"  # 取消
    SUBMIT = "submit"  # 提交
    REVIEW = "review"  # 审查
    PUBLISH = "publish"  # 发布
    ARCHIVE = "archive"  # 归档

    # === 财务动作 ===
    PAY = "pay"  # 支付
    REFUND = "refund"  # 退款
    INVOICE = "invoice"  # 开票

    # === 系统动作 ===
    EXPORT = "export"  # 导出数据
    IMPORT = "import"  # 导入数据
    BACKUP = "backup"  # 备份
    RESTORE = "restore"  # 恢复


class Resources(str, Enum):
    """资源枚举 - 业务领域中的核心实体.

    这些资源代表了业务中的关键概念，
    应该与 DDD 的聚合根保持一致。
    """

    # === 用户管理 ===
    USER = "user"  # 用户
    PROFILE = "profile"  # 用户档案
    ACCOUNT = "account"  # 账户

    # === 产品管理 ===
    PRODUCT = "product"  # 产品
    CATEGORY = "category"  # 分类
    INVENTORY = "inventory"  # 库存
    CATALOG = "catalog"  # 目录

    # === 订单管理 ===
    ORDER = "order"  # 订单
    CART = "cart"  # 购物车
    PAYMENT = "payment"  # 支付
    SHIPPING = "shipping"  # 配送

    # === 内容管理 ===
    ARTICLE = "article"  # 文章
    COMMENT = "comment"  # 评论
    MEDIA = "media"  # 媒体文件

    # === 系统管理 ===
    SYSTEM = "system"  # 系统
    CONFIG = "config"  # 配置
    LOG = "log"  # 日志
    REPORT = "report"  # 报告

    # === 组织管理 ===
    ORGANIZATION = "organization"  # 组织
    TEAM = "team"  # 团队
    ROLE = "role"  # 角色
    PERMISSION = "permission"  # 权限


class PermissionFormats:
    """权限格式定义 - 统一的权限字符串格式."""

    # 标准格式：resource:action
    STANDARD: Final[str] = "{resource}:{action}"

    # 命名空间格式：namespace.resource:action
    NAMESPACED: Final[str] = "{namespace}.{resource}:{action}"

    # 层级格式：domain/resource:action
    HIERARCHICAL: Final[str] = "{domain}/{resource}:{action}"


# === 预定义权限常量 ===


class ProductPermissions:
    """产品相关权限 - 示例."""

    CREATE: Final[str] = f"{Resources.PRODUCT}:{Actions.CREATE}"  # product:create
    READ: Final[str] = f"{Resources.PRODUCT}:{Actions.READ}"  # product:read
    UPDATE: Final[str] = f"{Resources.PRODUCT}:{Actions.UPDATE}"  # product:update
    DELETE: Final[str] = f"{Resources.PRODUCT}:{Actions.DELETE}"  # product:delete
    MANAGE: Final[str] = f"{Resources.PRODUCT}:{Actions.MANAGE}"  # product:manage
    PUBLISH: Final[str] = f"{Resources.PRODUCT}:{Actions.PUBLISH}"  # product:publish
    ARCHIVE: Final[str] = f"{Resources.PRODUCT}:{Actions.ARCHIVE}"  # product:archive


class OrderPermissions:
    """订单相关权限 - 示例."""

    CREATE: Final[str] = f"{Resources.ORDER}:{Actions.CREATE}"  # order:create
    READ: Final[str] = f"{Resources.ORDER}:{Actions.READ}"  # order:read
    UPDATE: Final[str] = f"{Resources.ORDER}:{Actions.UPDATE}"  # order:update
    DELETE: Final[str] = f"{Resources.ORDER}:{Actions.DELETE}"  # order:delete
    CANCEL: Final[str] = f"{Resources.ORDER}:{Actions.CANCEL}"  # order:cancel
    APPROVE: Final[str] = f"{Resources.ORDER}:{Actions.APPROVE}"  # order:approve
    PAY: Final[str] = f"{Resources.PAYMENT}:{Actions.PAY}"  # payment:pay
    REFUND: Final[str] = f"{Resources.PAYMENT}:{Actions.REFUND}"  # payment:refund


class SystemPermissions:
    """系统管理权限 - 示例."""

    ADMIN: Final[str] = f"{Resources.SYSTEM}:{Actions.ADMIN}"  # system:admin
    CONFIG: Final[str] = f"{Resources.CONFIG}:{Actions.MANAGE}"  # config:manage
    BACKUP: Final[str] = f"{Resources.SYSTEM}:{Actions.BACKUP}"  # system:backup
    RESTORE: Final[str] = f"{Resources.SYSTEM}:{Actions.RESTORE}"  # system:restore
    EXPORT: Final[str] = f"{Resources.SYSTEM}:{Actions.EXPORT}"  # system:export


# === 权限组 ===


class PermissionGroups:
    """预定义的权限组合."""

    # 产品管理员 - 可以管理所有产品相关功能
    PRODUCT_ADMIN: Final[list[str]] = [
        ProductPermissions.CREATE,
        ProductPermissions.READ,
        ProductPermissions.UPDATE,
        ProductPermissions.DELETE,
        ProductPermissions.PUBLISH,
        ProductPermissions.ARCHIVE,
    ]

    # 订单处理员 - 可以处理订单但不能删除
    ORDER_PROCESSOR: Final[list[str]] = [
        OrderPermissions.READ,
        OrderPermissions.UPDATE,
        OrderPermissions.APPROVE,
        OrderPermissions.CANCEL,
    ]

    # 财务员 - 可以处理支付相关
    FINANCE_OFFICER: Final[list[str]] = [
        OrderPermissions.READ,
        OrderPermissions.PAY,
        OrderPermissions.REFUND,
    ]

    # 系统管理员 - 拥有所有系统权限
    SYSTEM_ADMIN: Final[list[str]] = [
        SystemPermissions.ADMIN,
        SystemPermissions.CONFIG,
        SystemPermissions.BACKUP,
        SystemPermissions.RESTORE,
        SystemPermissions.EXPORT,
    ]
