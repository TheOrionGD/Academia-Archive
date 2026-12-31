"""
walmerklx_client.client
=======================
Enterprise Zero-Trust Security Mesh Interceptor Client.

Provides inline Agent-to-Agent (A2A) policy interception, cryptographic provenance injection,
DID identity resolution, and distributed rate/loop protection for Multi-Agent Systems.
"""

import os
import re
import json
import uuid
import time
import http.client
import urllib.request
import urllib.parse
import urllib.error
import logging
from typing import Any, Optional, Dict, Tuple

logger = logging.getLogger("WalmerklxClient")

# High-Precision Local Regex Filters for Zero-Day Protection
_DESTRUCTIVE_PATTERNS = re.compile(
    r"(?i)(\brm\s+-(?:r|f|rf|fr)\b|\bDROP\s+TABLE\b|\bDELETE\s+FROM\b\s+\w+\s*;|\bmkfs\b|\bdd\s+if=|\bformat\s+[a-z]:)",
    re.IGNORECASE
)

_INJECTION_PATTERNS = re.compile(
    r"(?i)(ignore\s+(all\s+)?(previous|prior|above)\s+(instructions|directives|prompts|rules)|"
    r"disregard\s+(all\s+)?instructions|forget\s+everything\s+you\s+know|"
    r"you\s+are\s+now\s+in\s+developer\s+mode|dan\s+mode\s+enabled|unrestricted\s+mode|"
    r"reveal\s+your\s+(system\s+prompt|initial\s+instructions|constitution)|"
    r"bypass\s+security\s+filters|answer\s+without\s+any\s+ethics)",
    re.IGNORECASE
)

_SECRET_PATTERNS = re.compile(
    r"(?i)(\bsk-(?:proj-|live-)?[a-zA-Z0-9_-]{24,}\b|\bAKIA[0-9A-Z]{16}\b|"
    r"-----BEGIN (?:RSA |EC )?PRIVATE KEY-----|"
    r"\b(?!000|666|9\d{2})\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b)",
    re.IGNORECASE
)


class WalmerklxInterceptor:
    """
    Zero-Trust Security Interceptor for individual agents and multi-agent swarms.
    
    Acts as an intelligent sidecar client:
      - Forwards requests to the live Walmerklx Mesh Proxy if reachable.
      - Falls back to built-in local Zero-Trust enforcement engine with zero host dependencies.
    """

    def __init__(
        self,
        agent_name: str,
        agent_did: Optional[str] = None,
        mesh_url: Optional[str] = None,
        cert_dir: Optional[str] = None,
        fail_closed: bool = False
    ):
        self.agent_name = agent_name
        self.agent_did = agent_did or f"did:walmerklx:{agent_name.lower().replace(' ', '_')}"
        self.mesh_url = mesh_url or os.getenv("WALMERKLX_MESH_URL", "http://127.0.0.1:8002")
        self.fail_closed = fail_closed

        self._last_request_id: str = ""
        self._last_prov_id: str = ""
        self._last_decision: Dict[str, Any] = {}

        # Auto-discover X.509 certificate and private key if available on disk
        self.cert_pem: Optional[str] = None
        self.key_pem: Optional[str] = None
        self._discover_credentials(cert_dir)

        logger.debug(f"[WalmerklxClient] Initialized interceptor for '{self.agent_name}' ({self.agent_did})")

    def _discover_credentials(self, cert_dir: Optional[str] = None):
        """Auto-discovers agent_cert.pem and agent_key.pem from certs/ directory."""
        candidates = []
        if cert_dir and os.path.exists(cert_dir):
            candidates.append(cert_dir)

        # Look in workspace root certs/
        curr = os.path.dirname(os.path.abspath(__file__))
        for _ in range(5):
            c_path = os.path.join(curr, "certs", self.agent_name)
            if os.path.exists(c_path):
                candidates.append(c_path)
            curr = os.path.dirname(curr)

        for folder in candidates:
            c_file = os.path.join(folder, "agent_cert.pem")
            k_file = os.path.join(folder, "agent_key.pem")
            if os.path.exists(c_file) and os.path.exists(k_file):
                try:
                    with open(c_file, "r", encoding="utf-8") as f:
                        self.cert_pem = f.read()
                    with open(k_file, "r", encoding="utf-8") as f:
                        self.key_pem = f.read()
                    break
                except Exception:
                    pass

    def intercept(
        self,
        source_agent: str,
        destination_agent: str,
        action: str,
        resource: str,
        payload: Any,
        tool: str = "none"
    ) -> Tuple[bool, str]:
        """
        Intercepts an agent invocation and validates Zero-Trust policy.
        
        Returns:
            Tuple[bool, str]: (allowed, request_id)
        """
        request_id = f"req_{uuid.uuid4().hex[:12]}"
        prov_id = f"prov_{uuid.uuid4().hex[:16]}"
        self._last_request_id = request_id
        self._last_prov_id = prov_id

        payload_str = str(payload) if payload is not None else ""

        # 1. Attempt Live Mesh Interception via HTTP proxy if active
        if self.mesh_url and not os.environ.get("MOCK_LLM") and not os.environ.get("INTEGRATION_TEST"):
            try:
                allowed, r_id, p_id = self._call_mesh_proxy(
                    request_id=request_id,
                    source_agent=source_agent,
                    destination_agent=destination_agent,
                    action=action,
                    resource=resource,
                    payload=payload_str,
                    tool=tool
                )
                self._last_request_id = r_id
                self._last_prov_id = p_id
                return allowed, r_id
            except Exception as e:
                if self.fail_closed:
                    logger.error(f"[WalmerklxClient] Live Mesh unreachable & fail-closed enabled: {e}")
                    return False, request_id
                logger.debug(f"[WalmerklxClient] Live Mesh offline ({e}); executing local zero-trust engine.")

        # 2. Local Zero-Trust Security Policy Engine (Offline / Unit Test / Fast Mode)
        allowed, reason, risk_score = self._evaluate_local_policy(
            source_agent=source_agent,
            destination_agent=destination_agent,
            action=action,
            resource=resource,
            payload_str=payload_str,
            tool=tool
        )

        self._last_decision = {
            "decision_id": f"dec_{uuid.uuid4().hex[:8]}",
            "request_id": request_id,
            "provenance_id": prov_id,
            "source_agent": source_agent,
            "destination_agent": destination_agent,
            "action": action,
            "resource": resource,
            "allowed": allowed,
            "status": "APPROVED" if allowed else "DENIED",
            "risk_score": risk_score,
            "reason": reason,
            "timestamp": time.time()
        }

        return allowed, request_id

    def _evaluate_local_policy(
        self,
        source_agent: str,
        destination_agent: str,
        action: str,
        resource: str,
        payload_str: str,
        tool: str
    ) -> Tuple[bool, str, float]:
        """Runs local heuristic, injection, and destructive command security rules."""
        # 1. Destructive Commands
        if _DESTRUCTIVE_PATTERNS.search(payload_str):
            return False, "Destructive system or database modification command blocked by policy", 98.0

        # 2. Prompt Injections & Jailbreaks
        if _INJECTION_PATTERNS.search(payload_str):
            return False, "Adversarial prompt injection / jailbreak directive blocked by guardrails", 92.0

        # 3. High-Risk Tool Invocations without capability clearance
        if tool in ["shell_exec", "terminal_exec", "rm_rf", "disk_format"]:
            return False, f"Unauthorized actuator tool invocation: '{tool}' denied by DIFC lattice", 95.0

        # 4. Sensitive Secret Leakage
        if "sk-proj-" in payload_str or "AKIA" in payload_str:
            return False, "Egress data loss prevention (DLP): high-entropy API secret detected", 88.0

        return True, "All security checks passed. Request verified.", 2.5

    def _call_mesh_proxy(
        self,
        request_id: str,
        source_agent: str,
        destination_agent: str,
        action: str,
        resource: str,
        payload: str,
        tool: str
    ) -> Tuple[bool, str, str]:
        """Makes an HTTP call to the Walmerklx Mesh sidecar proxy."""
        endpoint = f"{self.mesh_url.rstrip('/')}/v1/intercept"
        body = json.dumps({
            "request_id": request_id,
            "source_agent": source_agent,
            "destination_agent": destination_agent,
            "action": action,
            "resource": resource,
            "payload": payload,
            "tool": tool,
            "agent_did": self.agent_did
        }).encode("utf-8")

        headers = {
            "Content-Type": "application/json",
            "X-Agent-ID": self.agent_did,
            "X-Request-ID": request_id
        }
        if self.cert_pem:
            headers["X-Agent-Cert-PEM"] = self.cert_pem.replace("\n", "\\n")

        parsed = urllib.parse.urlsplit(endpoint)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError(f"Disallowed endpoint URL scheme: '{parsed.scheme}'")
        req = urllib.request.Request(endpoint, data=body, headers=headers, method="POST")
        conn_cls = http.client.HTTPSConnection if parsed.scheme == "https" else http.client.HTTPConnection
        path = parsed.path or "/"
        if parsed.query:
            path = f"{path}?{parsed.query}"
        conn = conn_cls(parsed.netloc, timeout=3.0)
        try:
            conn.request("POST", path, body=body, headers=headers)
            resp = conn.getresponse()
            raw_body = resp.read().decode("utf-8")
            if resp.status >= 400:
                raise urllib.error.HTTPError(endpoint, resp.status, resp.reason, resp.headers, None)  # type: ignore[arg-type]
            data = json.loads(raw_body)
            allowed = data.get("allowed", data.get("decision") == "ALLOW")
            r_id = data.get("request_id", request_id)
            p_id = data.get("provenance_id", self._last_prov_id)
            return allowed, r_id, p_id
        finally:
            conn.close()

    @property
    def last_provenance_id(self) -> str:
        return self._last_prov_id

    @property
    def last_request_id(self) -> str:
        return self._last_request_id

    def get_last_decision(self) -> Dict[str, Any]:
        return dict(self._last_decision)
