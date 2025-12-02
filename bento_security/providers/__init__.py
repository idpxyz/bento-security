"""Authentication providers package."""

from .auth0 import Auth0AuthProvider
from .base import AuthProvider
from .logto import LogtoAuthProvider
from .m2m import M2MAuthMixin, M2MConfig

__all__ = [
    "AuthProvider",
    "Auth0AuthProvider",
    "LogtoAuthProvider",
    "M2MAuthMixin",
    "M2MConfig",
]
