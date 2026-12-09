"""
Walmerklx Client SDK
====================
Zero-Trust Security Mesh Client and Agent Interceptor SDK for Multi-Agent Systems.

Provides:
  - WalmerklxInterceptor: Inline A2A policy interceptor, provenance tracker, and DID registry client.
  - Exceptions: SecurityViolationError, PolicyDeniedError, MeshConnectionError.
"""

from .client import WalmerklxInterceptor
from .exceptions import SecurityViolationError, PolicyDeniedError, MeshConnectionError

__version__ = "1.0.0"
__all__ = [
    "WalmerklxInterceptor",
    "SecurityViolationError",
    "PolicyDeniedError",
    "MeshConnectionError",
]
