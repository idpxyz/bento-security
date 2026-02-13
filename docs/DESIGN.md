下面是**结合你原始版本 + Logto 集成 + 多租户租户自管用户/权限 + 独立服务形态**之后，重建的一份完整 Gatekeeper 设计说明书 1.1 版。你可以直接作为正式设计文档使用。

---

# 0. 概览（Overview）

## 0.1 目标

**Gatekeeper** 是整个 IDP 生态的 **身份与访问控制（IAM + Authorization）有界上下文**，并作为一个 **独立后端服务（独立项目）** 存在。它为所有业务 BC / 服务（例如 LOMS、Prism WMS、Origo PIM、Omnia、News CMS 等）提供：

* 统一的 **角色 / 权限 / 策略** 管理
* 统一的 **多租户隔离模型**
* 统一的 **授权决策服务（AuthZ Service）**
* 与外部 **IdP / SSO（当前默认 Logto，也可扩展：Keycloak / Auth0 / Azure AD 等）** 的集成适配层
* 支持 **租户管理员自助管理本租户用户、组织、角色与权限分配**

**重要边界：**

* **认证（Authentication / AuthN）**

  * 由外部 IdP（当前：Logto） + 各业务服务内部的 Platform Security（如 Bento Security 组件）负责
  * Gatekeeper 不负责用户名密码登录，不发 Access Token，不做登录 UI。
* **授权（Authorization / AuthZ）**

  * 由 Gatekeeper 负责
  * 基于 **Tenant / Org / User / TenantMembership / Role / Permission / Policy** 做领域级授权决策。

Gatekeeper 对外提供的是**纯后端能力**（HTTP/gRPC API + 事件），权限管理前端可以：

* 集成在统一平台控制台中作为“权限中心 / Gatekeeper 模块”，或
* 未来演进为独立 Admin UI，但不是当前 MVP 的硬要求。

---

## 0.2 设计原则

1. **DDD + 六边形架构**

   * 领域模型清晰：`Tenant / Organization / User / TenantMembership / Role / Permission / Policy / Actor`
   * Domain 不依赖具体安全框架、HTTP、JWT、Casbin，**只依赖抽象 Port**。

2. **AuthN / AuthZ 严格分离**

   * AuthN：`Logto → 业务后端 Platform Security → Principal`
   * AuthZ：`Principal → Actor → Gatekeeper 领域模型和策略 → 授权结果`

3. **多租户优先**

   * 所有权限决策都在 Tenant 范围内进行，默认严格隔离
   * 通过 `TenantMembership` 表达“用户在某租户下的身份和授权关系”

4. **组合 RBAC +（可选）ABAC**

   * 基础 RBAC：`Tenant + Org + User + TenantMembership + Role + Permission`
   * ABAC 可作为扩展：基于属性/标签/上下文（Policy）增强授权表达力

5. **可插拔策略引擎**

   * 内部策略模型可通过 Casbin/Oso/自研 Policy Engine 实现
   * Gatekeeper 对业务系统暴露的是领域接口，不暴露具体策略引擎细节

6. **服务独立 & 协作**

   * Gatekeeper 作为独立服务，有自己的数据库、迁移、部署、版本
   * 各业务服务通过 HTTP/gRPC/SDK 调用 Gatekeeper 完成授权判断

---

# 1. 上下文与职责（Context & Responsibilities）

## 1.1 在整体系统中的位置

**上游：**

* 外部 IdP：Logto（默认） / Keycloak / Auth0 / Azure AD / 自建 OIDC
* 各业务服务内的 Platform Security（如 Bento Security）：

  * 接收前端携带的 Access Token
  * 使用 Logto 提供的配置/JWKS 验证 Token
  * 解析得到 `Principal`（包含 `idp_user_id / tenant_id / claims` 等）

**下游：**

* 业务系统与 BC：

  * LOMS（物流订单）
  * Prism WMS（仓储执行）
  * Origo PIM / Catalog
  * Omnia / 电商平台
  * News CMS / Portal 等
* API Gateway / BFF：

  * 可以在网关层做粗粒度权限过滤（例如仅校验某些公共 scope）
  * 细粒度、领域内的权限决策委托给 Gatekeeper

**Peer BC / 服务：**

* Tenant BC：租户主数据（基本信息、计费状态）
* Organization / HR BC（如存在）：企业组织、人力角色等
* Audit / Log / Observability 服务：消费 Gatekeeper 的审计 & 领域事件

---

## 1.2 Gatekeeper 的职责范围

**必须负责：**

1. 多租户安全模型

   * `Tenant` 内的 `Organization / Role / Permission / Policy`
   * 租户管理员、平台管理员角色和边界
   * `TenantMembership`：用户在租户内的成员关系（用户属于哪些 Org、拥有哪些 Role）

2. 用户与角色 / 权限关系

   * 用户在租户内的角色分配（通过 `TenantMembership` 维护）
   * 用户在组织层级内的角色（例如：门店经理 / 仓库主管）

3. 统一权限模型

   * 权限命名规范（`orders.read`, `inventory.adjust` 等）
   * 权限 catalog 的全局规划，跨 BC 的空间规划（按资源域划分）

4. 授权决策服务

   * 单次 / 批量权限检查
   * 行级 / 资源级授权（resource-owner / org-scope / tenant-scope）
   * 组合 RBAC + Policy 评估

5. 审计与合规

   * 记录：谁在什么时间，对什么资源，尝试执行了什么操作，结果如何
   * 权限变更历史：谁授予 / 收回了哪些角色/权限给谁

**不负责 / 仅协作：**

* 用户登录流程（UI、密码、MFA） → 只由 Logto 等 IdP 完成
* Token 生命周期管理 → IdP 完成
* 业务字段级权限（比如字段是否可见） → 可由业务 BC 根据权限标签自行控制

---

# 2. 领域模型设计（Domain Model）

## 2.1 核心概念概览

* **Tenant（租户）**：跨所有服务的隔离边界。
* **Organization（组织）**：租户内部的组织树结构（部门、门店、仓库、区域等）。
* **User（用户）**：来自外部 IdP（Logto）的用户映射，代表自然人/账号；同一 User 可加入多个 Tenant。
* **TenantMembership（租户成员关系）**：**关键聚合**，表示某个 User 在某个 Tenant 中的身份、组织与角色集合。
* **Role（角色）**：权限集合，通常在租户内定义，可能带组织作用范围。
* **Permission（权限）**：最小授权单元，通常为 `资源 + 动作`。
* **Policy（策略，ABAC 可选）**：基于属性/条件的规则（时间、金额、标签、地理位置等）。
* **Actor（行动者）**：在领域内使用的“当前操作主体”，封装 `user_id / tenant_id / org_ids / roles / is_platform_admin`。
* **Resource（资源）**：授权时要操作的领域对象，如 Order、Warehouse、Product 等。
* **AuthZDecision（授权决策）**：允许 / 拒绝 + 原因（命中角色 / 策略）+ trace id。

---

## 2.2 聚合与边界

### 2.2.1 Tenant 聚合

**职责：**

* 管理租户生命周期（创建、启用/暂停/关闭）
* 管理租户级安全配置（是否允许自定义角色、可见权限范围等）

**主要字段（示意）：**

* `id: TenantId`
* `name: str`
* `status: TenantStatus`（Active / Suspended / Closed）
* `config: TenantSecurityConfig`

  * `allow_custom_roles: bool`
  * `allowed_permission_prefixes: list[str]`（例如只允许某些权限集合）
  * 默认角色模板等

**重要不变量：**

* `Suspended / Closed` 的 Tenant 不允许成功通过任何授权检查（统一拒绝）。

---

### 2.2.2 Organization 聚合

**职责：**

* 表示租户内部的组织结构
* 为权限提供组织维度控制（某角色仅在特定 Org 有效）

**主要字段：**

* `id: OrgId`
* `tenant_id: TenantId`
* `parent_id: OrgId | None`
* `name: str`
* `path: OrgPath`（例如 `/Root/EastChina/WH-Shanghai-01`）
* `status: OrgStatus`

**不变量：**

* `tenant_id` 不可更改（Org 不跨租户）
* 组织形成有根树，不允许环

---

### 2.2.3 User 聚合

**职责：**

* 映射外部 IdP（Logto）用户，实现 Gatekeeper 内的稳定标识
* 与多个 `TenantMembership` 关联

**主要字段：**

* `id: UserId`（Gatekeeper 内部主键）
* `idp_provider: str`（例如 `"logto"`）
* `idp_user_id: str`（Logto 的 `sub`）
* `display_name: str`
* `email: str | None`
* `status: UserStatus`（Active / Disabled）

**不变量：**

* `(idp_provider, idp_user_id)` 全局唯一
* `User` 不直接承载租户/角色信息，通过 `TenantMembership` 表达

---

### 2.2.4 TenantMembership 聚合（租户成员，关键）

**职责：**

* 表示“某个 User 在某个 Tenant 下的成员身份与授权基础信息”
* 租户管理员主要操作的对象：邀请、禁用、分配角色、设置所属组织

**主要字段：**

* `id: MembershipId`
* `tenant_id: TenantId`
* `user_id: UserId`
* `org_ids: list[OrgId]`（该成员所属组织，可多选）
* `role_ids: list[RoleId]`（该成员在本租户内拥有的角色）
* `status: MembershipStatus`（Active / Pending / Disabled）

**不变量：**

* `(tenant_id, user_id)` 组合下最多只允许一个 Active 的 Membership
* `status != Active` 的 Membership 不参与授权决策

---

### 2.2.5 Role 聚合

**职责：**

* 表达“角色”，即一组可分配给成员的权限集合
* 关联租户范围及作用范围（Tenant-level / Org-level 等）

**主要字段：**

* `id: RoleId`
* `tenant_id: TenantId`
* `name: str`（租户内唯一）
* `code: str`（技术标识，可用于配置）
* `scope: RoleScope`（TenantLevel / OrgLevel / GlobalForTenant）
* `permissions: list[PermissionCode]`
* `assignable_to_orgs: list[OrgId] | None`（可选：仅在特定 Org 下可赋予）
* `is_system: bool`（平台预置角色，如 `tenant.admin`）

**不变量：**

* 一个 `tenant_id` 内 `name` 唯一
* `scope` 一旦设定，不允许从 OrgLevel 升级为 TenantLevel（避免权限爆炸式提升）

---

### 2.2.6 Permission 聚合 / 值对象

**定位：**

* 全局权限字典（Catalog），由平台管理员维护
* Gatekeeper 内部持久化一份字典/视图，Role 中只引用 `PermissionCode`

**推荐命名规范：**

* `resource.action`，例如：

  * `orders.read`
  * `orders.create`
  * `orders.cancel`
  * `inventory.view`
  * `inventory.adjust`
  * `warehouse.manage`

可选更细粒度：

* `orders.read.own` / `orders.read.all`
* `inventory.adjust.own_warehouse` 等

---

### 2.2.7 Policy 聚合（可选，ABAC 扩展）

当 RBAC 不足以表达需求（金额、时间窗、状态等）时，可引入：

**主要字段：**

* `id: PolicyId`
* `tenant_id: TenantId`
* `effect: Allow | Deny`
* `target_permissions: list[PermissionCode]`
* `subject_filter`: 针对特定 Role / User / Org 等
* `conditions: list[Condition]`（字段、比较符、值 —— 可序列化）

Gatekeeper 在授权时：

1. 先基于 RBAC 判断
2. 对命中的 Policy 集进行评估，最后生成 AuthZDecision

---

### 2.2.8 Actor 值对象

在 Gatekeeper 与所有业务系统之间统一使用 `Actor`：

```python
@dataclass(frozen=True)
class Actor:
    user_id: str              # Gatekeeper UserId
    tenant_id: str
    org_ids: tuple[str, ...]
    roles: tuple[str, ...]    # 当前租户下有效的 RoleId/Code
    is_platform_admin: bool = False
```

`Actor` 由业务系统基于 `Principal` + Gatekeeper 的 `TenantMembership` 信息派生，或者由 Gatekeeper 提供“获取 Actor”的接口。

---

## 2.3 领域服务

### 2.3.1 AuthorizationService（授权领域服务）

**职责：**

* 根据 `Actor + PermissionCode + Resource` 给出授权决策
* 处理租户隔离 / 组织范围 / 行级约束 / Policy

示例接口：

```python
class AuthorizationService:
    def ensure_can(
        self,
        actor: Actor,
        permission: PermissionCode,
        resource: Optional[DomainResource] = None,
    ) -> None:
        ...

    def can(
        self,
        actor: Actor,
        permission: PermissionCode,
        resource: Optional[DomainResource] = None,
    ) -> bool:
        ...
```

内部逻辑（简化）：

1. 校验 Tenant 状态（`Suspended/Closed` → 拒绝）
2. 基于 Actor 的 `roles` 解析出有效 Permission 集合
3. 检查是否包含目标 `permission`
4. 若有 Resource：

   * 检查 Resource 的 `tenant_id` 是否与 Actor 一致
   * 检查 Resource 所属 `org_id` 是否在 Actor `org_ids` 管辖范围内
   * 可扩展：owner、金额、状态等
5. 对命中的 Policy 集进行评估
6. 返回 `True/False` 或抛 `AccessDenied`

---

### 2.3.2 TenantIsolationService（租户隔离服务）

**职责：**

* 对于所有数据访问 & 授权决策，确保 tenant-scope 强隔离
* 提供统一方法：

  * 构造带 `tenant_id` 条件的查询
  * 验证 Resource 的 `tenant_id` 是否匹配当前 Actor 的 `tenant_id`

---

### 2.3.3 RoleAssignmentService（角色分配服务）

**职责：**

* 为租户管理员提供高层 API：

  * 给某个 `TenantMembership` 分配 Role / 撤销 Role
  * 保证不会出现越权分配（如普通租户管理员不能赋予平台级角色）
* 触发领域事件：

  * `RoleAssignedToUser`
  * `RoleRevokedFromUser`

---

## 2.4 领域事件

部分示例：

* `TenantCreated`
* `TenantSuspended`
* `UserCreatedFromIdP`
* `UserInvitedToTenant`
* `UserRemovedFromTenant`
* `RoleCreated`
* `RolePermissionsChanged`
* `RoleAssignedToUser`
* `RoleRevokedFromUser`

事件用途：

* 其他 BC（如本地缓存、审计、报表）消费
* 权限变更的审计追踪

---

# 3. 应用层设计（Application Layer）

## 3.1 Use Case 分类

### 3.1.1 管理类 Use Case（平台 & 租户）

**平台管理员：**

* 创建 / 编辑 / 冻结 / 关闭租户
* 管理全局权限字典（Permission Catalog）
* 创建 / 管理平台预置角色模板（如 `tenant.admin`）
* 为某人赋予某租户的租户管理员身份

**租户管理员：**

* 管理本租户组织结构（Org Tree）
* 在平台允许范围内创建 / 编辑 / 删除本租户角色
* 从权限字典中为角色配置权限
* 邀请用户加入本租户（创建 TenantMembership）
* 管理本租户 `TenantMembership` 的状态与角色分配

### 3.1.2 运行时授权 Use Case（业务系统调用）

* 单次权限检查：`check_permission(actor, permission, resource)`
* 批量权限检查：`batch_check(actor, [(permission, resource)...])`
* 查询用户在某租户下的有效权限列表（用于前端菜单控制）
* 查询某资源可操作用户（逆向授权，选人/抄送场景）

---

## 3.2 Application 服务示例

### 3.2.1 CheckPermissionUseCase

```python
@dataclass
class CheckPermissionCommand:
    actor: Actor
    permission: str
    resource_descriptor: ResourceDescriptor | None  # 调用方传资源描述


class CheckPermissionHandler(CommandHandler[CheckPermissionCommand, bool]):
    def __init__(
        self,
        authz_service: AuthorizationService,
        resource_resolver: ResourceResolverPort,
    ) -> None:
        self._authz_service = authz_service
        self._resource_resolver = resource_resolver

    async def handle(self, cmd: CheckPermissionCommand) -> bool:
        resource = None
        if cmd.resource_descriptor is not None:
            resource = await self._resource_resolver.resolve(cmd.resource_descriptor)
        return self._authz_service.can(cmd.actor, cmd.permission, resource)
```

---

## 3.3 Ports（应用层端口）

* `AuthorizationPort`（面向其他服务）

  * 例如：`ensure_permission(actor, permission, resource)`

* `ResourceResolverPort`

  * 声明如何根据资源描述（`type + id`）解析出领域 Resource
  * 可由 Gatekeeper 内部实现（如果资源信息通过调用方直接传入，解析可以很轻量），或通过业务服务提供接口

* `IdentityProviderPort`

  * 用于从 IdP（Logto）同步/查询用户基础数据（如 display_name、邮箱、状态）

---

# 4. 接口层（Interfaces）

## 4.1 HTTP API（FastAPI）

### 4.1.1 运行时授权 API（给业务系统）

**示例：`POST /v1/authz/check`**

请求体：

```json
{
  "actor": {
    "user_id": "u-123",
    "tenant_id": "t-001",
    "org_ids": ["org-01"],
    "roles": ["tenant.admin"]
  },
  "permission": "orders.cancel",
  "resource": {
    "type": "order",
    "id": "ord-2025-0001",
    "tenant_id": "t-001"
  }
}
```

响应：

```json
{
  "allowed": true,
  "reason": "role: tenant.admin",
  "policy_id": null,
  "trace_id": "..."
}
```

也可以提供 gRPC 接口（`AuthzService.Check` / `AuthzService.BatchCheck`）以支持高并发低延迟调用。

---

### 4.1.2 管理 API（平台 & 租户）

**平台管理：**

* `GET /v1/tenants`
* `POST /v1/tenants`
* `PATCH /v1/tenants/{tenant_id}`
* `GET /v1/permissions`（全局字典）
* `POST /v1/permissions`（仅平台可维护）
* `POST /v1/tenants/{tenant_id}/system-roles`（平台预置角色）

**租户管理：**

* 组织管理：

  * `GET /v1/tenants/{tenant_id}/orgs/tree`
  * `POST /v1/tenants/{tenant_id}/orgs`
* 角色管理：

  * `GET /v1/tenants/{tenant_id}/roles`
  * `POST /v1/tenants/{tenant_id}/roles`
  * `POST /v1/tenants/{tenant_id}/roles/{role_id}/permissions`
* 成员管理（TenantMembership）：

  * `GET /v1/tenants/{tenant_id}/memberships`
  * `POST /v1/tenants/{tenant_id}/memberships`（邀请/绑定用户）
  * `POST /v1/tenants/{tenant_id}/memberships/{membership_id}/roles`（分配/撤销角色）

这些 API 均由 Gatekeeper 自身进行 AuthZ，确保：

* 平台管理接口仅平台管理员可访问
* 租户管理接口只能由对应租户具有相应管理权限的 Actor 调用

---

## 4.2 与 Platform Security（Logto + Bento Security）集成

**典型调用链：**

1. 浏览器 → 访问业务前端（如 LOMS UI）
2. 业务前端通过 Logto SDK 进行登录，拿到 Access Token
3. 前端携带 Access Token 调用 LOMS API
4. LOMS 后端使用 Platform Security（Bento Security）：

   * 校验 Access Token（Logto JWKS）
   * 构造 `Principal`：

     ```python
     @dataclass(frozen=True)
     class Principal:
         idp_provider: str   # "logto"
         idp_user_id: str    # logto sub
         tenant_id: str      # 当前请求租户（claim 或 path/header）
         claims: dict[str, Any]
     ```
5. LOMS 通过 Gatekeeper 获取/构造 `Actor`：

   * 调 Gatekeeper：`GET /v1/actors/resolve?tenant_id=...&idp_user_id=...`
   * Gatekeeper 根据 User + TenantMembership 构造 Actor 并返回
6. LOMS 调用 Gatekeeper `/v1/authz/check` 判断权限
7. 若允许，LOMS 在自身领域逻辑中继续检查业务规则（订单状态、金额等）

**示例（路由层伪代码）：**

```python
@router.post("/internal/authz/check")
async def check_permission(
    request: CheckPermissionRequest,
    principal: Principal = Depends(get_current_principal),
    handler: CheckPermissionHandler = Depends(get_check_permission_handler),
):
    actor = await resolve_actor_from_principal(principal)  # 调 Gatekeeper 获取 Actor 或本地缓存
    cmd = CheckPermissionCommand(
        actor=actor,
        permission=request.permission,
        resource_descriptor=request.resource,
    )
    allowed = await handler.execute(cmd)
    return {"allowed": allowed}
```

---

# 5. 基础设施层（Infrastructure）

## 5.1 持久化（SQLAlchemy 2.x）

### 5.1.1 表结构概览（简化）

* `gk_tenants`
* `gk_orgs`
* `gk_users`
* `gk_tenant_memberships`
* `gk_membership_orgs`（membership 与 org 多对多）
* `gk_roles`
* `gk_role_permissions`
* `gk_permissions`（权限字典）
* `gk_policies`（ABAC 策略，可选）
* `gk_audit_logs`

要求：

* 所有与授权相关的表（除了纯平台配置表）都包含 `tenant_id` 字段
* 高频查询字段建立索引：

  * `gk_tenant_memberships (tenant_id, user_id)`
  * `gk_roles (tenant_id, name)`
  * `gk_role_permissions (role_id, permission_code)`

---

## 5.2 策略引擎适配（Casbin / Oso / 自研）

采用 **Port + Adapter 模式**：

* Port：`PolicyEnginePort`（在 `AuthorizationService` 内部注入）
* Adapter 示例：

  * `CasbinPolicyEngine`
  * `OsoPolicyEngine`
  * 或自研 `SqlPolicyEngine`

适配器职责：

* 将 Gatekeeper 的 `Actor / Permission / Resource` 映射为策略引擎所需的 subject/object/action/ctx
* 调用策略引擎进行评估，返回 allow/deny
* Gatekeeper 不直接暴露策略引擎类型给业务服务

---

## 5.3 缓存 / 性能优化

* 缓存粒度：

  * **角色 → 权限列表**：基于 `role_id` 或 `(tenant_id, role_code)`
  * **Actor → 有效权限集合**：在短 TTL 内缓存（例如 10 秒）
* 缓存实现：

  * Redis / 本地 LRU / Hybrid
* 注意：

  * 对于高频 `/authz/check`，优先走内存 + Redis 缓存，尽量减少 DB 命中
  * 对权限变更事件（角色变更、membership 变更）及时清理相关缓存

---

## 5.4 事件总线集成

* 采用 Outbox 模式保证与 DB 的最终一致性
* 事件通过 Kafka / RabbitMQ / NATS 等投递

事件示例：

* `iam.role.created`
* `iam.role.updated`
* `iam.membership.role-assigned`
* `iam.membership.role-revoked`
* `iam.permission.updated`

消费方示例：

* 各业务 BC 本地权限缓存服务
* Audit/BI 报表服务
* 安全风控分析服务

---

# 6. 模块与目录结构（独立项目视角）

Gatekeeper 作为一个 **独立项目/服务** 的推荐目录：

```text
gatekeeper/
  app/
    main.py               # FastAPI/gRPC 启动入口
    container.py          # 组装根/依赖注入
  core/
    domain/
      models/
        tenant.py
        organization.py
        user.py
        membership.py
        role.py
        permission.py
        policy.py
        actor.py
      services/
        authorization_service.py
        role_assignment_service.py
        tenant_isolation_service.py
      events/
        tenant_events.py
        role_events.py
        user_events.py
        membership_events.py

    application/
      commands/
        create_tenant.py
        assign_role_to_user.py
        add_membership.py
        check_permission.py
      queries/
        list_user_permissions.py
        list_tenant_roles.py
        resolve_actor.py
      ports/
        authz_port.py              # 对业务服务暴露的抽象
        resource_resolver_port.py
        identity_provider_port.py
        policy_engine_port.py

  infrastructure/
    db/
      models.py                    # SQLAlchemy models
      repositories.py
      uow.py
    policy/
      casbin_policy_engine.py
    messaging/
      outbox.py
      event_publisher.py
    http/
      routers/
        authz.py                   # /v1/authz/*
        admin_tenant.py            # 平台级租户管理
        admin_roles.py             # 租户角色管理
        admin_memberships.py       # 租户成员管理
      dependencies.py
    config/
      settings.py

  tests/
    unit/
    integration/
    e2e/

  pyproject.toml
  README.md
```

> 若你仍采用大 monorepo，也可以在 `services/gatekeeper/` 下使用类似结构，本质保持 Gatekeeper 为独立服务即可。

---

# 7. 非功能性要求（NFR）

## 7.1 性能

* 单个 `/authz/check` 调用内部处理目标 < 5ms（不含网络）
* 对批量授权的高频场景提供 `/v1/authz/batch-check`，减少 RTT
* 合理使用缓存降低 DB 与策略引擎调用

## 7.2 可观测性

* 每次授权请求记录：

  * `actor`（user_id、tenant_id、roles）
  * `permission`
  * `resource_descriptor`
  * `decision`（allow / deny）
  * `reason`（命中哪个 role/policy）
  * `trace_id`
* 接入日志系统 & Trace（如 OpenTelemetry），贯穿：

  * Gateway → 业务服务 → Gatekeeper → DB/Cache

## 7.3 安全性

* Gatekeeper 自身 API 必须通过 Logto Token + Gatekeeper AuthZ 双层保护：

  * 平台管理 API 仅平台管理员可访问
  * 租户管理 API 仅对应租户具有管理权限的 Actor 可访问
* 防止权限提升：

  * 限制租户管理员能创建的角色范围（只在平台允许的权限集合内）
  * 禁止普通租户角色创建/编辑平台级角色
  * 对关键操作（角色编辑、成员角色变更）记录审计日志，必要时可支持双人审批

---

# 8. 总结与下一步（Summary & Next Steps）

这份重建后的 Gatekeeper 设计说明书：

* 保留了你原来的 **DDD + 六边形 + AuthN/AuthZ 分离** 框架；
* 明确 Gatekeeper 是一个 **独立服务/项目**；
* 引入了和 Logto 集成下的 **Principal → Actor** 路径；
* 强化了 **TenantMembership** 作为多租户用户/权限管理的核心聚合；
* 保留 RBAC 主干，并预留 ABAC（Policy）扩展空间。

**建议的落地顺序（MVP）：**

1. 完成 `Tenant / User / TenantMembership / Role / Permission` 的 SQLAlchemy 模型 & Repository
2. 实现基础 `AuthorizationService`（纯 RBAC，先不做 Policy）
3. 打通 `/v1/authz/check` + 若干管理 API（创建角色、分配角色、创建 membership）
4. 在一个业务服务（比如 LOMS）上完成 `Logto → Principal → Actor → Gatekeeper` 的完整调用链
5. 再逐步补充：

   * 组织维度（Org Tree）
   * ABAC Policy
   * 审计与 Outbox 事件
   * 平台控制台中的 Gatekeeper 管理界面模块

如果你需要，下一步可以直接在这个设计说明书基础上拆成：

* 一份 **MVP 实现蓝图（接口 + 表结构 + FastAPI 代码骨架）**，
* 再配一份 **“LOMS 如何使用 Gatekeeper” 的集成说明**，方便团队多 BC 协同落地。
