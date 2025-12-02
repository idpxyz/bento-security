"""Flask example application with bento-security.

This example shows how to integrate bento-security with Flask.

Run:
    python flask_example.py
"""

from flask import Flask, g, jsonify

from bento_security.flask import (
    add_security_middleware,
    get_current_user,
    require_authentication,
    require_permission,
    require_role,
)
from bento_security.providers.logto import LogtoAuthProvider

# Create Flask app
app = Flask(__name__)

# Configure authentication provider
auth_provider = LogtoAuthProvider(
    endpoint="https://your-app.logto.app",
    app_id="your-app-id",
    app_secret="your-secret",
    resource_indicator="https://api.example.com"
)

# Add security middleware
add_security_middleware(app, auth_provider)


# Example 1: Public endpoint (no authentication required)
@app.route("/public")
def public_endpoint():
    """Public endpoint accessible without authentication."""
    return jsonify({"message": "Hello, World!"})


# Example 2: Protected endpoint (authentication required)
@app.route("/protected")
@require_authentication
async def protected_endpoint():
    """Protected endpoint requiring authentication."""
    user = get_current_user()
    return jsonify({
        "message": "Protected data",
        "user_id": user.id,
        "username": user.username
    })


# Example 3: Permission-based endpoint
@app.route("/products", methods=["POST"])
@require_permission("product:create")
async def create_product():
    """Create product endpoint requiring specific permission."""
    user = get_current_user()
    
    # Your business logic here
    product_data = {
        "name": "New Product",
        "created_by": user.id
    }
    
    return jsonify({
        "message": "Product created",
        "product": product_data
    }), 201


# Example 4: Role-based endpoint
@app.route("/admin")
@require_role("admin")
async def admin_panel():
    """Admin panel requiring admin role."""
    user = get_current_user()
    
    return jsonify({
        "message": "Admin panel",
        "user_id": user.id,
        "permissions": user.permissions,
        "roles": user.roles
    })


# Example 5: Manual permission check
@app.route("/custom-check")
@require_authentication
async def custom_check():
    """Endpoint with custom permission logic."""
    user = get_current_user()
    
    # Check multiple permissions
    required_permissions = ["product:read", "product:write"]
    if not user.has_all_permissions(required_permissions):
        return jsonify({
            "error": "Insufficient permissions",
            "required": required_permissions
        }), 403
    
    return jsonify({
        "message": "Access granted",
        "user_permissions": user.permissions
    })


# Example 6: User info endpoint
@app.route("/me")
@require_authentication
async def get_me():
    """Get current user information."""
    user = get_current_user()
    
    return jsonify({
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "permissions": user.permissions,
        "roles": user.roles,
        "tenant_id": user.tenant_id,
        "metadata": user.metadata
    })


# Example 7: Conditional authentication
@app.route("/optional-auth")
async def optional_auth():
    """Endpoint where authentication is optional."""
    user = get_current_user()
    
    if user:
        return jsonify({
            "message": "Welcome back!",
            "user_id": user.id
        })
    else:
        return jsonify({
            "message": "Hello, guest!"
        })


# Error handlers
@app.errorhandler(401)
def unauthorized(error):
    """Handle unauthorized errors."""
    return jsonify({"error": "Unauthorized"}), 401


@app.errorhandler(403)
def forbidden(error):
    """Handle forbidden errors."""
    return jsonify({"error": "Forbidden"}), 403


if __name__ == "__main__":
    print("Flask Example Application")
    print("=" * 60)
    print("\nEndpoints:")
    print("- GET  /public        - Public endpoint")
    print("- GET  /protected     - Requires authentication")
    print("- POST /products      - Requires 'product:create' permission")
    print("- GET  /admin         - Requires 'admin' role")
    print("- GET  /custom-check  - Custom permission check")
    print("- GET  /me            - Get current user info")
    print("- GET  /optional-auth - Optional authentication")
    print("\nStarting server on http://localhost:5000")
    print("=" * 60)
    
    app.run(debug=True, port=5000)
