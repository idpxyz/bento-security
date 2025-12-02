"""Django example application with bento-security.

This example shows how to integrate bento-security with Django.
"""

# settings.py configuration
SETTINGS_EXAMPLE = """
# Django settings.py

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Your apps here
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # Add bento-security middleware
    'bento_security.django.SecurityMiddleware',  # ← Add this
]

# Configure authentication provider
from bento_security.providers.logto import LogtoAuthProvider

BENTO_AUTH_PROVIDER = LogtoAuthProvider(
    endpoint="https://your-app.logto.app",
    app_id="your-app-id",
    app_secret="your-secret",
    resource_indicator="https://api.example.com"
)
"""

# views.py example
VIEWS_EXAMPLE = """
# views.py

from django.http import JsonResponse
from bento_security.django import (
    require_authentication,
    require_permission,
    get_current_user
)


# Example 1: Public endpoint (no authentication required)
def public_endpoint(request):
    return JsonResponse({"message": "Hello, World!"})


# Example 2: Protected endpoint (authentication required)
@require_authentication
async def protected_endpoint(request):
    user = get_current_user(request)
    return JsonResponse({
        "message": "Protected data",
        "user_id": user.id,
        "username": user.username
    })


# Example 3: Permission-based endpoint
@require_permission("product:create")
async def create_product(request):
    user = get_current_user(request)
    
    # Your business logic here
    product_data = {
        "name": "New Product",
        "created_by": user.id
    }
    
    return JsonResponse({
        "message": "Product created",
        "product": product_data
    })


# Example 4: Multiple permissions check
from bento_security.models import CurrentUser

async def admin_only(request):
    user: CurrentUser = get_current_user(request)
    
    if not user:
        return JsonResponse({"error": "Authentication required"}, status=401)
    
    if not user.has_role("admin"):
        return JsonResponse({"error": "Admin role required"}, status=403)
    
    return JsonResponse({
        "message": "Admin panel",
        "permissions": user.permissions,
        "roles": user.roles
    })
"""

# urls.py example
URLS_EXAMPLE = """
# urls.py

from django.urls import path
from . import views

urlpatterns = [
    # Public endpoint
    path('public/', views.public_endpoint, name='public'),
    
    # Protected endpoints
    path('protected/', views.protected_endpoint, name='protected'),
    path('products/', views.create_product, name='create_product'),
    path('admin/', views.admin_only, name='admin'),
]
"""

# Testing example
TESTING_EXAMPLE = """
# tests.py

from django.test import TestCase, AsyncClient
from bento_security.providers.base import AuthProvider
from bento_security.models import CurrentUser


class MockAuthProvider(AuthProvider):
    \"\"\"Mock auth provider for testing.\"\"\"
    
    async def get_current_user(self, request):
        # Return test user
        return CurrentUser(
            id="test-user",
            username="test",
            email="test@example.com",
            permissions=["product:create", "product:read"],
            roles=["user"]
        )
    
    async def get_current_tenant(self, request):
        return None
    
    async def get_user_permissions(self, user_id):
        return ["product:create", "product:read"]


class ProductAPITest(TestCase):
    
    async def test_create_product_with_permission(self):
        client = AsyncClient()
        
        # Mock authentication
        response = await client.post(
            '/products/',
            json={"name": "Test Product"},
            headers={"Authorization": "Bearer test-token"}
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('product', response.json())
"""

if __name__ == "__main__":
    print("Django Example Application")
    print("=" * 60)
    print("\n1. Settings Configuration:")
    print(SETTINGS_EXAMPLE)
    print("\n2. Views Example:")
    print(VIEWS_EXAMPLE)
    print("\n3. URLs Configuration:")
    print(URLS_EXAMPLE)
    print("\n4. Testing Example:")
    print(TESTING_EXAMPLE)
