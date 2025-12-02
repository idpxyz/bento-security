# Bento Security

**Framework-agnostic authentication and authorization for Python web applications.**

Supports FastAPI, Django, Flask, and any Python web framework through a unified, extensible interface.

## Features

- 🔐 **Multiple Auth Providers**: Logto, Auth0, Keycloak, and custom providers
- 🌐 **Framework Agnostic**: Works with FastAPI, Django, Flask, and more
- 🎯 **CQRS Integration**: Seamless integration with CommandHandler and QueryHandler
- 🛡️ **Declarative Security**: Use decorators to secure endpoints and handlers
- 🤖 **M2M Authentication**: Machine-to-Machine authentication support
- 👥 **Multi-tenant**: Optional tenant isolation support
- 📊 **Permission & Roles**: Fine-grained access control
- 🧪 **Easy Testing**: Mock-friendly design for unit tests
- 🔧 **Type Safe**: Complete type hints with Python 3.11+

## Installation

```bash
# Core library (framework-agnostic)
pip install bento-security

# With FastAPI
pip install bento-security[fastapi]

# With Django
pip install bento-security[django]

# With Flask
pip install bento-security[flask]

# All frameworks
pip install bento-security[all]
```

## Quick Start

### 1. Setup Authentication Provider

```python
from bento_security.providers import LogtoAuthProvider

auth_provider = LogtoAuthProvider(
    endpoint="https://your-app.logto.app",
    app_id="your-app-id",
    app_secret="your-app-secret"
)
```

### 2. Framework Integration

#### **FastAPI**

```python
from fastapi import FastAPI
from bento_security.fastapi import add_security_middleware

app = FastAPI()
add_security_middleware(app, auth_provider)
```

#### **Django**

```python
# settings.py
MIDDLEWARE = [
    ...
    'bento_security.django.SecurityMiddleware',
]

from bento_security.providers.logto import LogtoAuthProvider
BENTO_AUTH_PROVIDER = LogtoAuthProvider(...)
```

#### **Flask**

```python
from flask import Flask
from bento_security.flask import add_security_middleware

app = Flask(__name__)
add_security_middleware(app, auth_provider)
```

### 3. Secure Your Handlers

```python
from bento_security import secured_command_handler, SecurityContext
from bento.application.cqrs import CommandHandler

@secured_command_handler(
    permissions=["Products.Create"],
    audit=True
)
class CreateProductHandler(CommandHandler[CreateProductCommand, str]):
    async def handle(self, command: CreateProductCommand):
        # Security is automatically handled!
        current_user = SecurityContext.current_user()
        
        product = Product.create(
            name=command.name,
            price=command.price,
            created_by=current_user.id
        )
        
        repo = self.uow.repository(Product)
        await repo.save(product)
        return str(product.id)
```

## Usage Examples

### Command Handler with Permissions

```python
@secured_command_handler(
    permissions=["Orders.Create", "Orders.Manage"],
    roles=["user"],
    audit=True
)
class CreateOrderHandler(CommandHandler[CreateOrderCommand, str]):
    async def handle(self, command):
        user = SecurityContext.current_user()
        # ... business logic
```

### Query Handler with Authentication

```python  
@secured_query_handler(
    permissions=["Products.Read"]
)
class GetProductHandler(QueryHandler[GetProductQuery, ProductDTO]):
    async def handle(self, query):
        # Only authenticated users with Products.Read permission
        return await self.get_product_by_id(query.product_id)
```

### Multi-tenant Support

```python
@secured_command_handler(permissions=["Data.Write"])
class ProcessDataHandler(CommandHandler[ProcessDataCommand, None]):
    async def handle(self, command):
        user = SecurityContext.current_user()
        tenant = SecurityContext.current_tenant()
        
        # Data is automatically isolated by tenant
        # ... business logic
```

## Authentication Providers

### Logto

```python
from bento_security.providers import LogtoAuthProvider

provider = LogtoAuthProvider(
    endpoint="https://your-app.logto.app", 
    app_id="your-app-id",
    app_secret="your-app-secret"
)
```

### Custom Provider

```python
from bento_security.providers import AuthProvider

class CustomAuthProvider(AuthProvider):
    async def get_current_user(self, request):
        # Extract user from your auth system
        token = extract_token(request)
        return validate_and_get_user(token)
        
    async def get_current_tenant(self, request):
        # Extract tenant information  
        return get_tenant_from_request(request)
```

## FastAPI Integration

### Dependencies

```python
from fastapi import Depends
from bento_security.fastapi import get_current_user_dependency

@router.get("/profile")
async def get_profile(
    current_user: CurrentUser = Depends(get_current_user_dependency())
):
    return {"user": current_user.username}
```

### Middleware Configuration

```python
from bento_security import SecurityConfig, add_security_middleware_with_config

config = SecurityConfig(
    auth_provider=provider,
    add_user_header=True,
    add_tenant_header=True,
    error_on_auth_failure=False
)

add_security_middleware_with_config(app, config)
```

## Testing

```python
from bento_security import SecurityContext, CurrentUser

async def test_create_product():
    # Set up security context for testing
    test_user = CurrentUser(
        id="test-user-id",
        username="testuser",
        permissions=["Products.Create"]
    )
    
    SecurityContext.set_current_user(test_user)
    
    # Test your secured handler
    handler = CreateProductHandler(mock_uow)
    result = await handler.execute(command)
    
    assert result is not None
```

## Architecture

Bento Security follows the same principles as Bento Framework:

- **Optional**: Doesn't affect bento-core's purity
- **Pluggable**: Support multiple authentication providers  
- **Declarative**: Use decorators for clean code
- **CQRS Compatible**: Extends existing CommandHandler/QueryHandler seamlessly

```
┌─────────────────┐    ┌──────────────────┐
│   FastAPI       │    │  Authentication  │
│   Middleware    │───▶│  Provider        │
└─────────────────┘    └──────────────────┘
         │                       │
         ▼                       ▼
┌─────────────────┐    ┌──────────────────┐
│ Security        │    │ Security         │
│ Context         │◀───│ Decorators       │
└─────────────────┘    └──────────────────┘
         │                       │
         ▼                       ▼
┌─────────────────┐    ┌──────────────────┐
│ CQRS           │    │ Business         │
│ Handlers       │    │ Logic            │
└─────────────────┘    └──────────────────┘
```

## 📚 Documentation

### **Guides**
- [Django & Flask Integration Guide](./docs/guides/DJANGO_FLASK_GUIDE.md) - Complete guide for Django and Flask
- [Framework Independence](./docs/guides/FRAMEWORK_INDEPENDENCE.md) - Understanding framework-agnostic design

### **Architecture**
- [Architecture Documentation](./docs/architecture/) - Design principles and decisions
- [Refactoring Guide](./docs/architecture/REFACTORING_GUIDE.md) - Migration from framework-specific to agnostic

### **Implementation**
- [Django & Flask Implementation](./docs/implementation/DJANGO_FLASK_IMPLEMENTATION.md) - SDK implementation details
- [JWT Implementation](./docs/implementation/JWT_IMPLEMENTATION_SUMMARY.md) - JWT authentication details
- [M2M Authentication](./docs/implementation/M2M_AUTHENTICATION_SUMMARY.md) - M2M implementation

📖 **[Full Documentation Index](./docs/README.md)**

## 💻 Examples

- **FastAPI**: [Modern FastAPI App](./examples/modern_fastapi_app/) - Complete runnable example
- **Flask**: [Flask Example](./examples/flask_example.py) - Runnable Flask application
- **Django**: [Django Example](./examples/django_example.py) - Django integration code

🚀 **[All Examples](./examples/README.md)**

## License

MIT License - see LICENSE file for details.
