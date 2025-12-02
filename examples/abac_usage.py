#!/usr/bin/env python3
"""ABAC (Attribute-Based Access Control) Usage Examples.

This file demonstrates how to use the new has_permission_for_resource method
for context-aware permission checking in real-world scenarios.
"""

import os
import sys

# Add the core path directly to avoid provider imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bento_security", "core"))

from models import CurrentUser


def example_ecommerce_platform():
    """Example: E-commerce platform with seller permissions."""

    print("🛒 E-commerce Platform Example")
    print("=" * 40)

    # Regular seller
    seller = CurrentUser(
        id="seller_123",
        username="john_seller",
        permissions=["product:read", "product:write", "order:read"],
        roles=["seller"],
        metadata={"store_id": "store_789", "seller_level": "premium"},
    )

    print(f"👤 Seller: {seller.username}")
    print(f"🏪 Store: {seller.metadata['store_id']}")
    print()

    # Can seller edit their own product?
    can_edit_own = seller.has_permission_for_resource(
        "product:write",
        {
            "owner_id": "seller_123"  # Their own product
        },
    )
    print(f"✅ Can edit own product: {can_edit_own}")

    # Can seller edit another seller's product?
    can_edit_other = seller.has_permission_for_resource(
        "product:write",
        {
            "owner_id": "seller_456"  # Different seller
        },
    )
    print(f"❌ Can edit other's product: {can_edit_other}")

    # Can seller view public products?
    can_view_public = seller.has_permission_for_resource("product:read", {"visibility": "public"})
    print(f"🌍 Can view public products: {can_view_public}")

    print()


def example_document_management():
    """Example: Document management with department access."""

    print("📄 Document Management Example")
    print("=" * 40)

    # HR employee
    hr_employee = CurrentUser(
        id="emp_456",
        username="jane_hr",
        permissions=["document:read", "document:write"],
        roles=["employee"],
        metadata={
            "department": "hr",
            "clearance_level": "confidential",
            "access_tags": ["hr", "payroll"],
        },
    )

    print(f"👤 Employee: {hr_employee.username}")
    print(f"🏢 Department: {hr_employee.metadata['department']}")
    print(f"🔒 Clearance: {hr_employee.metadata['clearance_level']}")
    print()

    # Can access HR department document?
    can_access_hr = hr_employee.has_permission_for_resource("document:read", {"department": "hr"})
    print(f"📋 Can access HR documents: {can_access_hr}")

    # Can access Marketing department document?
    can_access_marketing = hr_employee.has_permission_for_resource(
        "document:read", {"department": "marketing"}
    )
    print(f"📈 Can access Marketing documents: {can_access_marketing}")

    # Can access payroll document (tag-based)?
    can_access_payroll = hr_employee.has_permission_for_resource(
        "document:read", {"tags": ["payroll", "confidential"]}
    )
    print(f"💰 Can access payroll documents: {can_access_payroll}")

    # Can access engineering document (no matching tags)?
    can_access_eng = hr_employee.has_permission_for_resource(
        "document:read", {"tags": ["engineering", "code"]}
    )
    print(f"⚙️ Can access engineering documents: {can_access_eng}")

    print()


def example_multi_tenant_saas():
    """Example: Multi-tenant SaaS with organization isolation."""

    print("🏢 Multi-tenant SaaS Example")
    print("=" * 40)

    # User from Organization A
    user_org_a = CurrentUser(
        id="user_789",
        username="alice_admin",
        permissions=["report:read", "report:write", "user:manage"],
        roles=["org_admin"],
        metadata={"organization_id": "org_a", "department": "operations"},
    )

    print(f"👤 User: {user_org_a.username}")
    print(f"🏛️ Organization: {user_org_a.metadata['organization_id']}")
    print()

    # Can access reports from same organization?
    can_access_same_org = user_org_a.has_permission_for_resource(
        "report:read", {"organization_id": "org_a", "visibility": "internal"}
    )
    print(f"📊 Can access same org reports: {can_access_same_org}")

    # Can access reports from different organization?
    can_access_diff_org = user_org_a.has_permission_for_resource(
        "report:read", {"organization_id": "org_b", "visibility": "internal"}
    )
    print(f"🚫 Can access different org reports: {can_access_diff_org}")

    # Can access public reports?
    can_access_public = user_org_a.has_permission_for_resource(
        "report:read",
        {
            "organization_id": "org_b",  # Different org
            "visibility": "public",  # But public visibility
        },
    )
    print(f"🌍 Can access public reports: {can_access_public}")

    print()


def example_admin_override():
    """Example: Admin users bypassing context restrictions."""

    print("👑 Admin Override Example")
    print("=" * 40)

    # System admin
    admin = CurrentUser(
        id="admin_001",
        username="system_admin",
        permissions=["user:read", "system:manage"],
        roles=["admin"],  # Admin role enables override
        metadata={"clearance": "system"},
    )

    print(f"👤 Admin: {admin.username}")
    print(f"🔐 Role: {admin.roles}")
    print()

    # Admin accessing user from different organization
    can_access_cross_org = admin.has_permission_for_resource(
        "user:read",
        {
            "organization_id": "some_other_org",
            "department": "secret_department",
            "owner_id": "someone_else",
        },
    )
    print(f"🎯 Admin cross-org access: {can_access_cross_org}")

    # Regular user would be denied the same access
    regular_user = CurrentUser(
        id="user_002",
        username="regular_user",
        permissions=["user:read"],  # Same base permission
        roles=["user"],  # No admin role
        metadata={"organization_id": "different_org"},
    )

    can_regular_access = regular_user.has_permission_for_resource(
        "user:read",
        {
            "organization_id": "some_other_org",
            "department": "secret_department",
            "owner_id": "someone_else",
        },
    )
    print(f"❌ Regular user same access: {can_regular_access}")

    print()


def example_complex_scenario():
    """Example: Complex scenario with multiple attributes."""

    print("🔗 Complex Multi-Attribute Example")
    print("=" * 40)

    # Team lead with multiple access patterns
    team_lead = CurrentUser(
        id="lead_123",
        username="team_lead",
        permissions=["project:read", "project:write", "task:assign"],
        roles=["team_lead"],
        metadata={
            "department": "engineering",
            "organization_id": "tech_corp",
            "access_tags": ["backend", "frontend", "mobile"],
            "team": "platform",
        },
    )

    print(f"👤 Team Lead: {team_lead.username}")
    print(f"🏢 Department: {team_lead.metadata['department']}")
    print(f"🎯 Access Tags: {team_lead.metadata['access_tags']}")
    print()

    # Scenario 1: Own project (should pass via ownership)
    own_project = team_lead.has_permission_for_resource(
        "project:write",
        {
            "owner_id": "lead_123",  # Owned by them
            "department": "marketing",  # Different department
            "visibility": "private",
        },
    )
    print(f"🏠 Own project (diff dept): {own_project}")

    # Scenario 2: Dept project, not owner (should pass via department)
    dept_project = team_lead.has_permission_for_resource(
        "project:write",
        {
            "owner_id": "other_dev",  # Not owned by them
            "department": "engineering",  # Same department
            "visibility": "internal",
        },
    )
    print(f"🏢 Department project: {dept_project}")

    # Scenario 3: Tagged project (should pass via tags)
    tagged_project = team_lead.has_permission_for_resource(
        "project:read",
        {
            "owner_id": "external_team",
            "department": "design",
            "tags": ["mobile", "ios"],  # "mobile" matches their access_tags
            "visibility": "internal",
            "organization_id": "tech_corp",  # Same organization
        },
    )
    print(f"🏷️ Tagged project: {tagged_project}")

    # Scenario 4: No access (should fail)
    no_access = team_lead.has_permission_for_resource(
        "project:write",
        {
            "owner_id": "external_contractor",
            "department": "finance",  # Different department
            "tags": ["accounting", "legal"],  # No matching tags
            "visibility": "private",
            "organization_id": "other_corp",  # Different organization
        },
    )
    print(f"🚫 No access scenario: {no_access}")

    print()


if __name__ == "__main__":
    print("🎯 ABAC Usage Examples")
    print("=" * 50)
    print()

    example_ecommerce_platform()
    example_document_management()
    example_multi_tenant_saas()
    example_admin_override()
    example_complex_scenario()

    print("✨ All examples demonstrate different ABAC scenarios!")
    print("📚 Use these patterns in your application's business logic.")
