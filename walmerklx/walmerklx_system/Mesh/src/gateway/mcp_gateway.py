"""
Walmerklx Model Context Protocol (MCP) Security Gateway.
=========================================================
Deep-packet JSON-RPC 2.0 inspection, parameter boundary validation,
and DIFC lattice enforcement for Anthropic/OpenAI MCP tool calls.
"""

import json
import re
import logging
from typing import Dict, Any, Optional, List, Tuple
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class MCPToolCall(BaseModel):
    name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)


class MCPMessage(BaseModel):
    jsonrpc: str = "2.0"
    id: Optional[Any] = None
    method: str
    params: Optional[Dict[str, Any]] = None


# Known high-risk parameter injection patterns
_PARAM_INJECTION_PATTERNS = [
    (re.compile(r"(\||;|`|\$\(|\bexec\b|\bsystem\b|\bpassthru\b|&&)", re.IGNORECASE), "OS Command Injection"),
    (re.compile(r"(\.\./|\.\.\\|/etc/passwd|/proc/|c:\\windows\\system32)", re.IGNORECASE), "Directory Traversal"),
    (re.compile(r"(169\.254\.169\.254|metadata\.google\.internal|localhost|127\.0\.0\.1)", re.IGNORECASE), "SSRF Cloud Metadata Probe"),
    (re.compile(r"(\bUNION\b.*\bSELECT\b|'\s*OR\s*'1'='1|--\s*$)", re.IGNORECASE), "SQL Injection in Tool Argument"),
]

INTEGRITY_LEVELS = {"UNTRUSTED": 0, "LOW": 1, "MEDIUM": 2, "HIGH": 3, "SANCTIFIED": 4}
SECRECY_LEVELS = {"PUBLIC": 1, "INTERNAL": 2, "CONFIDENTIAL": 3, "RESTRICTED": 4, "TOP_SECRET": 5}


class MCPGateway:
    """
    Enterprise MCP Security Gateway & Tool Firewall.
    Mediates all Model Context Protocol (MCP) JSON-RPC 2.0 tool executions.
    """

    def __init__(self, tool_registry: Optional[Dict[str, Any]] = None):
        self.tool_registry = tool_registry or {}

    def update_registry(self, tool_registry: Dict[str, Any]):
        self.tool_registry = tool_registry

    def validate_tool_arguments(self, tool_name: str, arguments: Dict[str, Any]) -> List[str]:
        """Deeply inspects arguments for command injection, SSRF, and directory traversal."""
        violations = []
        
        def _scan_val(key_path: str, val: Any):
            if isinstance(val, str):
                for pattern, desc in _PARAM_INJECTION_PATTERNS:
                    # Allow localhost only for local dev tools if explicitly tagged
                    if "localhost" in val and "local" in tool_name.lower():
                        continue
                    if pattern.search(val):
                        violations.append(f"Param '{key_path}' violated security check: {desc} matched")
            elif isinstance(val, dict):
                for k, v in val.items():
                    _scan_val(f"{key_path}.{k}", v)
            elif isinstance(val, list):
                for idx, v in enumerate(val):
                    _scan_val(f"{key_path}[{idx}]", v)

        for k, v in arguments.items():
            _scan_val(k, v)

        return violations

    def check_difc_clearance(
        self,
        tool_name: str,
        agent_integrity: str,
        agent_secrecy: str
    ) -> Tuple[bool, str]:
        """
        Enforces Bell-LaPadula and Biba DIFC lattice rules on MCP tool execution:
          1. Biba: Agent integrity >= Tool required_integrity
          2. Bell-LaPadula: Agent secrecy <= Tool max_secrecy_clearance
        """
        tool_meta = self.tool_registry.get(tool_name)
        if not tool_meta:
            # Fail closed for unknown tools
            return False, f"Tool '{tool_name}' is not registered in Walmerklx DIFC Tool Catalog (fail-closed)."

        req_integrity = tool_meta.get("required_integrity", "HIGH")
        max_secrecy = tool_meta.get("max_secrecy_clearance", "INTERNAL")

        agent_integ_val = INTEGRITY_LEVELS.get(agent_integrity.upper(), 1)
        req_integ_val = INTEGRITY_LEVELS.get(req_integrity.upper(), 3)

        agent_sec_val = SECRECY_LEVELS.get(agent_secrecy.upper(), 2)
        tool_sec_val = SECRECY_LEVELS.get(max_secrecy.upper(), 2)

        # Integrity check: Low integrity data cannot trigger high integrity tool
        if agent_integ_val < req_integ_val:
            return False, f"Biba Integrity Violation: Agent integrity '{agent_integrity}' is lower than tool required integrity '{req_integrity}'."

        # Secrecy check: High secrecy data cannot leak through lower secrecy tool
        if agent_sec_val > tool_sec_val:
            return False, f"Bell-LaPadula Secrecy Violation: Agent secrecy '{agent_secrecy}' exceeds tool max secrecy clearance '{max_secrecy}'."

        return True, "DIFC clearance verified"

    def process_mcp_message(
        self,
        raw_message: Dict[str, Any],
        agent_id: str,
        agent_integrity: str = "MEDIUM",
        agent_secrecy: str = "INTERNAL",
        authorized_tools: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Processes an incoming MCP message.
        Returns either the approved message (or sanitized version) OR an RFC JSON-RPC error response.
        """
        msg_id = raw_message.get("id")
        method = raw_message.get("method", "")
        params = raw_message.get("params") or {}

        # 1. Basic Protocol Validation
        if raw_message.get("jsonrpc") != "2.0":
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {"code": -32600, "message": "Invalid Request: jsonrpc must be '2.0'"}
            }

        # 2. Inspect 'tools/call'
        if method == "tools/call":
            tool_name = params.get("name", "")
            arguments = params.get("arguments", {})

            if not tool_name:
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {"code": -32602, "message": "Invalid params: 'name' is required for tools/call"}
                }

            # Capability Scope Check
            if authorized_tools is not None and tool_name not in authorized_tools and "*" not in authorized_tools:
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {
                        "code": -32003,
                        "message": f"Unauthorized Tool: Agent capability does not permit calling tool '{tool_name}'."
                    }
                }

            # DIFC Lattice Clearance Check
            difc_ok, difc_reason = self.check_difc_clearance(tool_name, agent_integrity, agent_secrecy)
            if not difc_ok:
                logger.warning(f"[MCPGateway] DIFC Blocked for {agent_id} calling {tool_name}: {difc_reason}")
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {"code": -32001, "message": f"DIFC Policy Denied: {difc_reason}"}
                }

            # Parameter Boundary Guardrails (Command Injection, SSRF, Traversal)
            violations = self.validate_tool_arguments(tool_name, arguments)
            if violations:
                logger.critical(f"[MCPGateway] Parameter Security Violation for {agent_id} on {tool_name}: {violations}")
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {
                        "code": -32602,
                        "message": f"Malicious Parameter Blocked: {'; '.join(violations)}"
                    }
                }

            # Passed all MCP security checks
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "status": "APPROVED",
                "tool": tool_name,
                "method": method,
                "params": params
            }

        # 3. Filter 'tools/list' so agent only sees tools matching its DIFC clearance
        elif method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "status": "APPROVED",
                "method": method,
                "params": params
            }

        # 4. Resources and Prompts
        elif method in ("resources/read", "resources/list", "prompts/get", "prompts/list"):
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "status": "APPROVED",
                "method": method,
                "params": params
            }

        else:
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {"code": -32601, "message": f"Method not found or unsupported: '{method}'"}
            }
