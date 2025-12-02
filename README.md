# Bento Security

Optional security module for Bento Framework that provides authentication and authorization capabilities for CQRS handlers.

## Features

- 🔐 **Multiple Auth Providers**: Support for Logto, Auth0, Keycloak, and custom providers
- 🎯 **CQRS Integration**: Seamless integration with CommandHandler and QueryHandler
- 🛡️ **Declarative Security**: Use decorators to secure handlers
- 🔄 **FastAPI Ready**: Built-in FastAPI middleware and dependencies
- 👥 **Multi-tenant**: Optional tenant isolation support
- 📝 **Audit Logging**: Automatic audit trail for commands
- 🧪 **Easy Testing**: Context-based security for unit tests

## Installation

```bash
# Basic installation
pip install bento-security

# With Logto provider
pip install bento-security[logto]

# With Auth0 provider  
pip install bento-security[auth0]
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

### 2. Add Security Middleware

```python
from fastapi import FastAPI
from bento_security import add_security_middleware

app = FastAPI()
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

## License

MIT License - see LICENSE file for details.
