"""
walmerklx_client.exceptions
===========================
Exception hierarchy for Walmerklx Zero-Trust Security Mesh Client.
"""

class WalmerklxClientError(Exception):
    """Base exception for all Walmerklx client errors."""
    pass


class SecurityViolationError(WalmerklxClientError):
    """Raised when an operation is blocked by Zero-Trust policy enforcement."""
    def __init__(self, message: str, request_id: str = "", risk_level: str = "HIGH"):
        super().__init__(f"[Zero-Trust Violation] {message} (Request ID: {request_id}, Risk: {risk_level})")
        self.request_id = request_id
        self.risk_level = risk_level


class PolicyDeniedError(WalmerklxClientError):
    """Raised when OPA/DIFC lattice policy denies an access request."""
    def __init__(self, message: str, policy: str = "difc_lattice", reasons: list[str] | None = None):
        super().__init__(f"[Policy Denied] {message} (Policy: {policy})")
        self.policy = policy
        self.reasons = reasons or []


class MeshConnectionError(WalmerklxClientError):
    """Raised when unable to communicate with the live Walmerklx sidecar proxy."""
    pass
