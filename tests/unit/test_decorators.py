"""Unit tests for security decorators."""

from typing import Any

import pytest

from bento_security import (
    PermissionDeniedError,
    SecurityContext,
    UnauthorizedError,
    secured_command_handler,
    secured_query_handler,
)


# Mock CQRS base classes for testing
class MockCommand:
    """Mock command for testing."""

    pass


class MockQuery:
    """Mock query for testing."""

    pass


class MockCommandHandler:
    """Mock CommandHandler base class."""

    def __init__(self, uow: Any = None):
        self.uow = uow

    async def execute(self, command):
        return await self.handle(command)

    async def handle(self, command):
        raise NotImplementedError


class MockQueryHandler:
    """Mock QueryHandler base class."""

    def __init__(self, uow: Any = None):
        self.uow = uow

    async def execute(self, query):
        return await self.handle(query)

    async def handle(self, query):
        raise NotImplementedError


@pytest.mark.unit
class TestSecuredCommandHandlerDecorator:
    """Test @secured_command_handler decorator."""

    @pytest.mark.asyncio
    async def test_decorator_allows_authenticated_user_with_permission(self, sample_user):
        """Test decorator allows execution when user has permission."""
        SecurityContext.set_current_user(sample_user)

        @secured_command_handler(permissions=["read"])
        class TestHandler(MockCommandHandler):
            async def handle(self, command):
                return "success"

        handler = TestHandler()
        result = await handler.execute(MockCommand())

        assert result == "success"

    @pytest.mark.asyncio
    async def test_decorator_denies_user_without_permission(self, sample_user):
        """Test decorator denies execution when user lacks permission."""
        SecurityContext.set_current_user(sample_user)

        @secured_command_handler(permissions=["admin_only"])
        class TestHandler(MockCommandHandler):
            async def handle(self, command):
                return "success"

        handler = TestHandler()

        with pytest.raises(PermissionDeniedError, match="Permission denied: admin_only"):
            await handler.execute(MockCommand())

    @pytest.mark.asyncio
    async def test_decorator_denies_unauthenticated_user(self):
        """Test decorator denies execution when no user is authenticated."""

        @secured_command_handler(permissions=["read"])
        class TestHandler(MockCommandHandler):
            async def handle(self, command):
                return "success"

        handler = TestHandler()

        with pytest.raises(UnauthorizedError, match="Authentication required"):
            await handler.execute(MockCommand())

    @pytest.mark.asyncio
    async def test_decorator_with_require_auth_false(self):
        """Test decorator allows execution when require_auth=False."""

        @secured_command_handler(require_auth=False)
        class TestHandler(MockCommandHandler):
            async def handle(self, command):
                return "success"

        handler = TestHandler()
        result = await handler.execute(MockCommand())

        assert result == "success"

    @pytest.mark.asyncio
    async def test_decorator_with_multiple_permissions(self, sample_user_limited):
        """Test decorator with multiple permissions (all required)."""
        SecurityContext.set_current_user(sample_user_limited)

        @secured_command_handler(permissions=["read", "write"])
        class TestHandler(MockCommandHandler):
            async def handle(self, command):
                return "success"

        handler = TestHandler()

        # User only has "read", missing "write"
        with pytest.raises(PermissionDeniedError):
            await handler.execute(MockCommand())

    @pytest.mark.asyncio
    async def test_decorator_checks_role(self, sample_user):
        """Test decorator checks user role."""
        SecurityContext.set_current_user(sample_user)

        @secured_command_handler(roles=["admin"])
        class TestHandler(MockCommandHandler):
            async def handle(self, command):
                return "success"

        handler = TestHandler()
        result = await handler.execute(MockCommand())

        assert result == "success"

    @pytest.mark.asyncio
    async def test_decorator_denies_missing_role(self, sample_user_limited):
        """Test decorator denies when user lacks required role."""
        SecurityContext.set_current_user(sample_user_limited)

        @secured_command_handler(roles=["admin"])
        class TestHandler(MockCommandHandler):
            async def handle(self, command):
                return "success"

        handler = TestHandler()

        with pytest.raises(PermissionDeniedError, match="Role required: admin"):
            await handler.execute(MockCommand())

    @pytest.mark.asyncio
    async def test_decorator_without_permissions_and_roles(self, sample_user):
        """Test decorator with only authentication check."""
        SecurityContext.set_current_user(sample_user)

        @secured_command_handler()  # Only requires authentication
        class TestHandler(MockCommandHandler):
            async def handle(self, command):
                return "success"

        handler = TestHandler()
        result = await handler.execute(MockCommand())

        assert result == "success"


@pytest.mark.unit
class TestSecuredQueryHandlerDecorator:
    """Test @secured_query_handler decorator."""

    @pytest.mark.asyncio
    async def test_decorator_allows_authenticated_user_with_permission(self, sample_user):
        """Test decorator allows query execution when user has permission."""
        SecurityContext.set_current_user(sample_user)

        @secured_query_handler(permissions=["read"])
        class TestHandler(MockQueryHandler):
            async def handle(self, query):
                return {"data": "test"}

        handler = TestHandler()
        result = await handler.execute(MockQuery())

        assert result == {"data": "test"}

    @pytest.mark.asyncio
    async def test_decorator_denies_user_without_permission(self, sample_user_limited):
        """Test decorator denies query when user lacks permission."""
        SecurityContext.set_current_user(sample_user_limited)

        @secured_query_handler(permissions=["write"])
        class TestHandler(MockQueryHandler):
            async def handle(self, query):
                return {"data": "test"}

        handler = TestHandler()

        with pytest.raises(PermissionDeniedError, match="Permission denied: write"):
            await handler.execute(MockQuery())

    @pytest.mark.asyncio
    async def test_decorator_denies_unauthenticated_user(self):
        """Test decorator denies query when no user is authenticated."""

        @secured_query_handler(permissions=["read"])
        class TestHandler(MockQueryHandler):
            async def handle(self, query):
                return {"data": "test"}

        handler = TestHandler()

        with pytest.raises(UnauthorizedError, match="Authentication required"):
            await handler.execute(MockQuery())

    @pytest.mark.asyncio
    async def test_decorator_with_require_auth_false(self):
        """Test decorator allows query when require_auth=False."""

        @secured_query_handler(require_auth=False)
        class TestHandler(MockQueryHandler):
            async def handle(self, query):
                return {"data": "test"}

        handler = TestHandler()
        result = await handler.execute(MockQuery())

        assert result == {"data": "test"}

    @pytest.mark.asyncio
    async def test_decorator_checks_role(self, sample_user):
        """Test decorator checks user role for queries."""
        SecurityContext.set_current_user(sample_user)

        @secured_query_handler(roles=["user"])
        class TestHandler(MockQueryHandler):
            async def handle(self, query):
                return {"data": "test"}

        handler = TestHandler()
        result = await handler.execute(MockQuery())

        assert result == {"data": "test"}


@pytest.mark.unit
class TestDecoratorIntegration:
    """Test decorator integration scenarios."""

    @pytest.mark.asyncio
    async def test_audit_logging_on_success(self, sample_user, capsys):
        """Test audit logging when command succeeds."""
        SecurityContext.set_current_user(sample_user)

        @secured_command_handler(permissions=["write"], audit=True)
        class TestHandler(MockCommandHandler):
            async def handle(self, command):
                return "completed"

        handler = TestHandler()
        result = await handler.execute(MockCommand())

        assert result == "completed"

        # Check audit logs were printed
        captured = capsys.readouterr()
        assert "AUDIT: Command MockCommand started" in captured.out
        assert "AUDIT: Command MockCommand completed successfully" in captured.out

    @pytest.mark.asyncio
    async def test_audit_logging_on_error(self, sample_user, capsys):
        """Test audit logging when command execution fails (not auth)."""
        SecurityContext.set_current_user(sample_user)

        @secured_command_handler(permissions=["read"], audit=True)
        class TestHandler(MockCommandHandler):
            async def handle(self, command):
                raise ValueError("Business logic error")

        handler = TestHandler()

        with pytest.raises(ValueError, match="Business logic error"):
            await handler.execute(MockCommand())

        # Check audit logs were printed
        captured = capsys.readouterr()
        assert "AUDIT: Command MockCommand started" in captured.out
        assert "AUDIT: Command MockCommand failed" in captured.out

    @pytest.mark.asyncio
    async def test_multiple_decorators_composition(self, sample_user):
        """Test that secured decorators can work with other decorators."""
        SecurityContext.set_current_user(sample_user)

        def other_decorator(cls):
            """A simple test decorator."""
            original_handle = cls.handle

            async def wrapped_handle(self, command):
                result = await original_handle(self, command)
                return f"wrapped: {result}"

            cls.handle = wrapped_handle
            return cls

        @secured_command_handler(permissions=["read"])
        @other_decorator
        class TestHandler(MockCommandHandler):
            async def handle(self, command):
                return "success"

        handler = TestHandler()
        result = await handler.execute(MockCommand())

        # Both decorators should work
        assert "wrapped: success" in str(result)
