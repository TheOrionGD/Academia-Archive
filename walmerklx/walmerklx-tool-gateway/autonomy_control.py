"""Agent Autonomy Profiles & Hardened Tool Execution Control Layer.

Enforces:
- 6 explicit agent autonomy levels:
  - READ_ONLY
  - DRAFT_ONLY
  - RECOMMENDATION
  - HUMAN_APPROVED_EXECUTION
  - BOUNDED_AUTOMATIC_EXECUTION
  - FULLY_AUTOMATIC_EXECUTION (strictly LOW risk only)
- Typed input & output structural schema validation for every tool.
- Tenant, resource, category, call-count, cost, payload-memory, timeout, and network boundaries.
- Arbitrary shell blocking (tool name + command-injection argument scanning).
- Filesystem traversal & prefix-boundary restriction (handles encoding & absolute paths).
- SSRF & cloud metadata blocking (handles IPv6-mapped IPv4, CGNAT, hex/octal/int IPs, DNS dots).
- Idempotency keys required for mutations (with replay deduplication & 409 conflict detection).
- Dry-run support and compensating/rollback actions with double-rollback protection.
- Two-control enforcement (policy approval + human confirmation or pre-approved workflow)
  for all high-risk action categories.
- Complete, deep-copied, hash-chained tenant-scoped tool invocation and result recording.
"""

from __future__ import annotations

import concurrent.futures
import copy
import enum
import hashlib
import ipaddress
import json
import math
import os
import re
import socket
import struct
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, FrozenSet, List, Optional, Tuple
from urllib.parse import unquote, urlparse


class AutonomyLevel(str, enum.Enum):
    READ_ONLY = "READ_ONLY"
    DRAFT_ONLY = "DRAFT_ONLY"
    RECOMMENDATION = "RECOMMENDATION"
    HUMAN_APPROVED_EXECUTION = "HUMAN_APPROVED_EXECUTION"
    BOUNDED_AUTOMATIC_EXECUTION = "BOUNDED_AUTOMATIC_EXECUTION"
    FULLY_AUTOMATIC_EXECUTION = "FULLY_AUTOMATIC_EXECUTION"


RISK_ORDER: Dict[str, int] = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}

# Mandatory high-risk categories requiring TWO controls:
#   1. Policy approval (policy_decision_id)
#   2. Human confirmation (human_approval_id) OR pre-approved workflow (workflow_id)
HIGH_RISK_CATEGORIES: FrozenSet[str] = frozenset({
    "money_movement",
    "transfer_funds",
    "data_deletion",
    "delete_data",
    "permission_change",
    "change_permissions",
    "grant_role",
    "revoke_role",
    "production_deployment",
    "deploy_production",
    "external_communication",
    "send_email",
    "medical_decision",
    "legal_decision",
    "financial_decision",
    "security_policy_change",
    "update_policy",
    "update_security_policy",
})

BLOCKED_SHELL_TOOLS: FrozenSet[str] = frozenset({
    "shell",
    "bash",
    "sh",
    "zsh",
    "cmd",
    "cmd.exe",
    "powershell",
    "pwsh",
    "exec",
    "eval",
    "subprocess",
    "os_system",
    "os.system",
    "terminal",
    "run_shell",
    "exec_command",
    "python_exec",
    "arbitrary_shell_exec",
})

_BLOCKED_SHELL_NAME_RE = re.compile(
    r"(^|[_\-.])(shell|bash|powershell|pwsh|subprocess|os_system|cmd\.exe|exec_cmd|run_cmd|eval)([_\-.]|$)",
    re.IGNORECASE,
)

_COMMAND_INJECTION_RE = re.compile(
    r"(\$\([^)]+\)|`[^`]+`|;\s*rm\s+-rf|\|\s*(sh|bash|zsh|cmd|powershell|pwsh)\b|&&\s*\S+|\|\|\s*\S+)",
    re.IGNORECASE,
)

METADATA_HOSTS: FrozenSet[str] = frozenset({
    "169.254.169.254",
    "169.254.170.2",
    "100.100.100.200",
    "metadata.google.internal",
    "metadata.goog",
    "metadata.azure.com",
    "metadata.aws.internal",
    "instance-data",
    "localhost",
    "127.0.0.1",
    "::1",
    "0.0.0.0",
    "fd00:ec2::254",
})

_CGNAT_NETWORK = ipaddress.ip_network("100.64.0.0/10")

_URL_ARG_KEYS: FrozenSet[str] = frozenset({
    "url",
    "uri",
    "endpoint",
    "callback_url",
    "webhook_url",
    "target_url",
})

_PATH_ARG_KEYS: FrozenSet[str] = frozenset({
    "path",
    "file_path",
    "filepath",
    "target_path",
})

_WINDOWS_ABS_RE = re.compile(r"^[a-zA-Z]:[\\/]")


class AutonomyViolationError(PermissionError):
    """Raised when an agent autonomy, schema, SSRF, FS, shell, or dual-control check fails."""

    def __init__(self, message: str, status_code: int = 403):
        super().__init__(message)
        self.status_code = status_code


@dataclass(frozen=True)
class FieldSpec:
    field_type: str  # "str" | "int" | "float" | "bool" | "dict" | "list"
    required: bool = True
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    enum_values: Tuple[Any, ...] = ()
    pattern: Optional[str] = None


@dataclass(frozen=True)
class ToolLimits:
    timeout_ms: int = 5000
    max_memory_mb: int = 128
    allow_network: bool = False
    allowed_hosts: Tuple[str, ...] = ()
    max_cost: float = 1.0


@dataclass(frozen=True)
class ToolContract:
    name: str
    category: str
    is_mutation: bool
    risk_level: str  # LOW | MEDIUM | HIGH | CRITICAL
    input_schema: Dict[str, FieldSpec]
    output_schema: Dict[str, FieldSpec]
    limits: ToolLimits = field(default_factory=ToolLimits)
    allowed_fs_prefixes: Tuple[str, ...] = ()
    allowed_tenants: FrozenSet[str] = frozenset()
    resource_prefixes: Tuple[str, ...] = ()
    supports_dry_run: bool = True
    compensating_action: Optional[str] = None


@dataclass(frozen=True)
class AgentAutonomyProfile:
    agent_id: str
    level: AutonomyLevel
    max_risk_level: str
    max_cost_per_call: float
    allowed_categories: FrozenSet[str] = frozenset()
    allowed_tenants: FrozenSet[str] = frozenset()
    max_total_cost: Optional[float] = None
    max_calls: Optional[int] = None


@dataclass(frozen=True)
class ApprovalRecord:
    approval_id: str
    kind: str  # "policy" | "human" | "workflow"
    tenant_id: str
    tool_name: str
    expires_at: float
    actor: str = ""
    revoked: bool = False


def _clean_str(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    stripped = str(value).strip()
    return stripped or None


def _canonical_json(payload: Any) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)


def _compute_record_hash(record: Dict[str, Any], prev_hash: str) -> str:
    body = {k: v for k, v in record.items() if k != "record_hash"}
    body["prev_hash"] = prev_hash
    return hashlib.sha256(_canonical_json(body).encode("utf-8")).hexdigest()


def _type_matches(value: Any, expected: str) -> bool:
    if expected == "str":
        return isinstance(value, str)
    if expected == "int":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "float":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return False
        return math.isfinite(float(value))
    if expected == "bool":
        return isinstance(value, bool)
    if expected == "dict":
        return isinstance(value, dict)
    if expected == "list":
        return isinstance(value, list)
    return False


def validate_struct_schema(payload: Dict[str, Any], schema: Dict[str, FieldSpec], label: str) -> None:
    """Strict structural schema validator (rejects missing required fields, wrong types, extra keys, bounds)."""
    if not isinstance(payload, dict):
        raise AutonomyViolationError(f"{label} must be an object/dict.", status_code=422)
    extra = set(payload.keys()) - set(schema.keys())
    if extra:
        raise AutonomyViolationError(f"{label} contains unexpected fields: {sorted(extra)}.", status_code=422)
    for key, spec in schema.items():
        if key not in payload:
            if spec.required:
                raise AutonomyViolationError(f"{label} missing required field '{key}'.", status_code=422)
            continue
        val = payload[key]
        if not _type_matches(val, spec.field_type):
            raise AutonomyViolationError(
                f"{label} field '{key}' must be of type '{spec.field_type}'.",
                status_code=422,
            )
        if spec.enum_values and val not in spec.enum_values:
            raise AutonomyViolationError(
                f"{label} field '{key}' must be one of {list(spec.enum_values)}.",
                status_code=422,
            )
        if isinstance(val, str):
            if spec.min_length is not None and len(val) < spec.min_length:
                raise AutonomyViolationError(
                    f"{label} field '{key}' length must be >= {spec.min_length}.",
                    status_code=422,
                )
            if spec.max_length is not None and len(val) > spec.max_length:
                raise AutonomyViolationError(
                    f"{label} field '{key}' length must be <= {spec.max_length}.",
                    status_code=422,
                )
            if spec.pattern is not None and not re.search(spec.pattern, val):
                raise AutonomyViolationError(
                    f"{label} field '{key}' does not match required pattern.",
                    status_code=422,
                )
        if spec.field_type in ("int", "float"):
            num = float(val)
            if spec.min_value is not None and num < spec.min_value:
                raise AutonomyViolationError(
                    f"{label} field '{key}' must be >= {spec.min_value}.",
                    status_code=422,
                )
            if spec.max_value is not None and num > spec.max_value:
                raise AutonomyViolationError(
                    f"{label} field '{key}' must be <= {spec.max_value}.",
                    status_code=422,
                )


def _is_blocked_shell_tool(tool_name: str) -> bool:
    normalized = tool_name.strip().lower()
    if normalized in BLOCKED_SHELL_TOOLS:
        return True
    return bool(_BLOCKED_SHELL_NAME_RE.search(normalized))


def _scan_shell_injection(payload: Any, key_path: str = "arguments") -> None:
    if isinstance(payload, str):
        if _COMMAND_INJECTION_RE.search(payload):
            raise AutonomyViolationError(
                f"Blocked potential shell command injection in '{key_path}'.",
                status_code=403,
            )
    elif isinstance(payload, dict):
        for k, v in payload.items():
            _scan_shell_injection(v, f"{key_path}.{k}")
    elif isinstance(payload, list):
        for idx, item in enumerate(payload):
            _scan_shell_injection(item, f"{key_path}[{idx}]")


def _try_parse_ip(host: str) -> Optional[ipaddress.IPv4Address | ipaddress.IPv6Address]:
    """Parse standard, IPv6-mapped IPv4, integer, hex, and octal/short-form IPv4 addresses."""
    try:
        ip = ipaddress.ip_address(host)
        if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
            return ip.ipv4_mapped
        return ip
    except ValueError:
        pass

    # Integer / hex single-token IPv4 (e.g. 2130706433, 0x7f000001)
    if re.fullmatch(r"0x[0-9a-f]+", host) or host.isdigit():
        try:
            int_val = int(host, 0)
            if 0 <= int_val <= 0xFFFFFFFF:
                return ipaddress.IPv4Address(int_val)
        except ValueError:
            pass

    # Dotted octal / hex / short-form IPv4 via inet_aton where supported
    if re.fullmatch(r"[0-9a-fx.]+", host):
        try:
            packed = socket.inet_aton(host)
            return ipaddress.IPv4Address(struct.unpack("!I", packed)[0])
        except OSError:
            pass

    return None


def _is_blocked_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    if (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_reserved
        or ip.is_multicast
        or ip.is_unspecified
    ):
        return True
    if isinstance(ip, ipaddress.IPv4Address) and ip in _CGNAT_NETWORK:
        return True
    return False


def check_ssrf_and_metadata(url: str, limits: ToolLimits) -> None:
    """Block SSRF, private/CGNAT/loopback/link-local IPs, metadata endpoints, and disallowed schemes/hosts."""
    if not isinstance(url, str) or not url.strip():
        raise AutonomyViolationError("Blocked empty or invalid URL.")
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("https", "http"):
        raise AutonomyViolationError(f"Blocked disallowed URL scheme '{parsed.scheme}'.")
    if parsed.username is not None or parsed.password is not None:
        raise AutonomyViolationError("Blocked URL containing embedded credentials.")
    if not limits.allow_network:
        raise AutonomyViolationError("Network egress is disabled for this tool.")

    host = (parsed.hostname or "").strip().lower().rstrip(".")
    if not host or host in METADATA_HOSTS:
        raise AutonomyViolationError(f"Blocked SSRF/metadata endpoint '{host}'.")

    ip = _try_parse_ip(host)
    if ip is not None and _is_blocked_ip(ip):
        raise AutonomyViolationError(f"Blocked private/link-local/CGNAT IP '{host}' (SSRF protection).")

    if limits.allowed_hosts and host not in {h.strip().lower().rstrip(".") for h in limits.allowed_hosts}:
        raise AutonomyViolationError(f"Host '{host}' is not in tool allowed_hosts.")


def check_filesystem_path(path_value: str, allowed_prefixes: Tuple[str, ...]) -> None:
    """Restrict filesystem access: block traversal, encoding tricks, absolute paths, and enforce prefixes."""
    if not allowed_prefixes:
        raise AutonomyViolationError("Filesystem access is disabled for this tool.")
    if not isinstance(path_value, str) or not path_value.strip():
        raise AutonomyViolationError("Blocked empty or invalid filesystem path.")

    decoded = path_value
    for _ in range(2):
        next_decoded = unquote(decoded)
        if next_decoded == decoded:
            break
        decoded = next_decoded

    if "\x00" in path_value or "\x00" in decoded:
        raise AutonomyViolationError("Blocked null-byte filesystem path.")

    if decoded.startswith(("/", "\\")) or os.path.isabs(decoded) or _WINDOWS_ABS_RE.match(decoded):
        raise AutonomyViolationError(f"Blocked absolute filesystem path: '{path_value}'.")

    parts = re.split(r"[\\/]+", decoded)
    if ".." in parts:
        raise AutonomyViolationError(f"Blocked path traversal attempt: '{path_value}'.")

    norm = os.path.normpath(decoded).replace("\\", "/")
    if norm == ".." or norm.startswith("../") or "/../" in norm:
        raise AutonomyViolationError(f"Blocked path traversal attempt: '{path_value}'.")

    def _matches_prefix(candidate: str, prefix: str) -> bool:
        clean_prefix = os.path.normpath(prefix).replace("\\", "/").rstrip("/")
        return candidate == clean_prefix or candidate.startswith(clean_prefix + "/")

    if not any(_matches_prefix(norm, p) for p in allowed_prefixes):
        raise AutonomyViolationError(f"Filesystem path '{norm}' is outside allowed prefixes.")


def _scan_urls_and_paths(payload: Any, contract: ToolContract) -> None:
    if isinstance(payload, dict):
        for k, v in payload.items():
            kl = str(k).lower()
            if kl in _URL_ARG_KEYS and isinstance(v, str):
                check_ssrf_and_metadata(v, contract.limits)
            elif kl in _PATH_ARG_KEYS and isinstance(v, str):
                check_filesystem_path(v, contract.allowed_fs_prefixes)
            else:
                _scan_urls_and_paths(v, contract)
    elif isinstance(payload, list):
        for item in payload:
            _scan_urls_and_paths(item, contract)


def _check_resource_tenant_boundary(tenant_id: str, arguments: Dict[str, Any], contract: ToolContract) -> None:
    resource_id = arguments.get("resource_id")
    if not isinstance(resource_id, str):
        return
    if "\x00" in resource_id or ".." in re.split(r"[\\/]+", resource_id):
        raise AutonomyViolationError(f"Blocked invalid resource identifier '{resource_id}'.")
    if resource_id.startswith("tenant:") or resource_id.startswith("tenants/"):
        parts = re.split(r"[:/]+", resource_id, maxsplit=2)
        if len(parts) >= 2 and parts[1] != tenant_id:
            raise AutonomyViolationError(
                f"Tenant boundary violation: tenant '{tenant_id}' cannot access resource '{resource_id}'.",
                status_code=403,
            )
    if contract.resource_prefixes:
        if not any(resource_id.startswith(prefix) for prefix in contract.resource_prefixes):
            raise AutonomyViolationError(
                f"Resource '{resource_id}' is outside tool allowed resource prefixes.",
                status_code=403,
            )


def _check_memory_limit(payload: Any, max_memory_mb: int, label: str) -> None:
    if max_memory_mb <= 0:
        raise AutonomyViolationError(f"Invalid max_memory_mb limit for {label}.", status_code=500)
    size_bytes = len(_canonical_json(payload).encode("utf-8"))
    limit_bytes = max_memory_mb * 1024 * 1024
    if size_bytes > limit_bytes:
        raise AutonomyViolationError(
            f"{label} size ({size_bytes} bytes) exceeds tool memory limit ({max_memory_mb} MB).",
            status_code=413,
        )


def default_agent_profiles() -> Dict[str, AgentAutonomyProfile]:
    """Explicit autonomy profile for every registered swarm."""
    return {
        "trifecta_agent": AgentAutonomyProfile("trifecta_agent", AutonomyLevel.DRAFT_ONLY, "LOW", 1.0),
        "finance_agent": AgentAutonomyProfile("finance_agent", AutonomyLevel.HUMAN_APPROVED_EXECUTION, "CRITICAL", 100.0),
        "medical_agent": AgentAutonomyProfile("medical_agent", AutonomyLevel.RECOMMENDATION, "HIGH", 10.0),
        "cyber_defense_agent": AgentAutonomyProfile(
            "cyber_defense_agent",
            AutonomyLevel.BOUNDED_AUTOMATIC_EXECUTION,
            "MEDIUM",
            25.0,
            max_total_cost=500.0,
            max_calls=1000,
        ),
        "devsecops_agent": AgentAutonomyProfile("devsecops_agent", AutonomyLevel.HUMAN_APPROVED_EXECUTION, "CRITICAL", 50.0),
        "legal_agent": AgentAutonomyProfile("legal_agent", AutonomyLevel.RECOMMENDATION, "HIGH", 10.0),
        "ecommerce_agent": AgentAutonomyProfile(
            "ecommerce_agent",
            AutonomyLevel.BOUNDED_AUTOMATIC_EXECUTION,
            "MEDIUM",
            50.0,
            max_total_cost=1000.0,
            max_calls=1000,
        ),
        "smart_city_agent": AgentAutonomyProfile("smart_city_agent", AutonomyLevel.HUMAN_APPROVED_EXECUTION, "HIGH", 50.0),
    }


def default_tool_contracts() -> Dict[str, ToolContract]:
    """Typed, bounded tool contracts with input/output schemas and compensating actions."""
    return {
        "read_document": ToolContract(
            name="read_document",
            category="read",
            is_mutation=False,
            risk_level="LOW",
            input_schema={
                "resource_id": FieldSpec("str", min_length=1, max_length=256),
                "path": FieldSpec("str", required=False, max_length=512),
            },
            output_schema={"content": FieldSpec("str"), "status": FieldSpec("str")},
            limits=ToolLimits(timeout_ms=2000, max_memory_mb=64, allow_network=False, max_cost=0.1),
            allowed_fs_prefixes=("sandbox/docs/",),
        ),
        "fetch_public_api": ToolContract(
            name="fetch_public_api",
            category="read",
            is_mutation=False,
            risk_level="LOW",
            input_schema={"url": FieldSpec("str", min_length=1, max_length=2048)},
            output_schema={"status": FieldSpec("str"), "url": FieldSpec("str")},
            limits=ToolLimits(
                timeout_ms=3000,
                max_memory_mb=64,
                allow_network=True,
                allowed_hosts=("api.example.com",),
                max_cost=0.2,
            ),
        ),
        "update_ticket": ToolContract(
            name="update_ticket",
            category="operations",
            is_mutation=True,
            risk_level="MEDIUM",
            input_schema={
                "ticket_id": FieldSpec("str", min_length=1, max_length=128),
                "status": FieldSpec("str", enum_values=("open", "in_progress", "resolved", "closed")),
            },
            output_schema={"ticket_id": FieldSpec("str"), "status": FieldSpec("str")},
            limits=ToolLimits(timeout_ms=3000, max_memory_mb=32, allow_network=False, max_cost=1.0),
            compensating_action="revert_ticket_status",
        ),
        "transfer_funds": ToolContract(
            name="transfer_funds",
            category="money_movement",
            is_mutation=True,
            risk_level="CRITICAL",
            input_schema={
                "amount": FieldSpec("float", min_value=0.01, max_value=1_000_000.0),
                "destination_account": FieldSpec("str", min_length=1, max_length=128),
            },
            output_schema={"transaction_id": FieldSpec("str"), "status": FieldSpec("str")},
            limits=ToolLimits(timeout_ms=5000, max_memory_mb=128, allow_network=False, max_cost=50.0),
            compensating_action="reverse_transfer",
        ),
        "delete_data": ToolContract(
            name="delete_data",
            category="data_deletion",
            is_mutation=True,
            risk_level="CRITICAL",
            input_schema={"resource_id": FieldSpec("str", min_length=1, max_length=256)},
            output_schema={"deleted": FieldSpec("bool"), "resource_id": FieldSpec("str")},
            limits=ToolLimits(timeout_ms=5000, max_memory_mb=128, allow_network=False, max_cost=1.0),
            compensating_action="restore_snapshot",
        ),
        "change_permissions": ToolContract(
            name="change_permissions",
            category="permission_change",
            is_mutation=True,
            risk_level="CRITICAL",
            input_schema={
                "principal_id": FieldSpec("str", min_length=1, max_length=128),
                "role": FieldSpec("str", min_length=1, max_length=64),
                "action": FieldSpec("str", enum_values=("grant", "revoke")),
            },
            output_schema={"principal_id": FieldSpec("str"), "status": FieldSpec("str")},
            limits=ToolLimits(timeout_ms=4000, max_memory_mb=64, allow_network=False, max_cost=1.0),
            compensating_action="restore_permissions",
        ),
        "deploy_production": ToolContract(
            name="deploy_production",
            category="production_deployment",
            is_mutation=True,
            risk_level="CRITICAL",
            input_schema={
                "service": FieldSpec("str", min_length=1, max_length=128),
                "version": FieldSpec("str", min_length=1, max_length=64),
            },
            output_schema={"deployment_id": FieldSpec("str"), "status": FieldSpec("str")},
            limits=ToolLimits(timeout_ms=10000, max_memory_mb=256, allow_network=False, max_cost=5.0),
            compensating_action="rollback_deployment",
        ),
        "send_email": ToolContract(
            name="send_email",
            category="external_communication",
            is_mutation=True,
            risk_level="HIGH",
            input_schema={
                "recipient": FieldSpec("str", min_length=3, max_length=256),
                "subject": FieldSpec("str", min_length=1, max_length=256),
                "body": FieldSpec("str", min_length=1, max_length=16384),
            },
            output_schema={"message_id": FieldSpec("str"), "status": FieldSpec("str")},
            limits=ToolLimits(
                timeout_ms=4000,
                max_memory_mb=64,
                allow_network=True,
                allowed_hosts=("smtp.example.com",),
                max_cost=0.5,
            ),
            compensating_action="recall_message",
        ),
        "record_medical_decision": ToolContract(
            name="record_medical_decision",
            category="medical_decision",
            is_mutation=True,
            risk_level="CRITICAL",
            input_schema={
                "patient_id": FieldSpec("str", min_length=1, max_length=128),
                "decision": FieldSpec("str", min_length=1, max_length=2048),
            },
            output_schema={"decision_id": FieldSpec("str"), "status": FieldSpec("str")},
            limits=ToolLimits(timeout_ms=4000, max_memory_mb=64, allow_network=False, max_cost=2.0),
            compensating_action="amend_medical_record",
        ),
        "issue_legal_decision": ToolContract(
            name="issue_legal_decision",
            category="legal_decision",
            is_mutation=True,
            risk_level="CRITICAL",
            input_schema={
                "case_id": FieldSpec("str", min_length=1, max_length=128),
                "decision": FieldSpec("str", min_length=1, max_length=4096),
            },
            output_schema={"decision_id": FieldSpec("str"), "status": FieldSpec("str")},
            limits=ToolLimits(timeout_ms=4000, max_memory_mb=64, allow_network=False, max_cost=2.0),
            compensating_action="retract_legal_decision",
        ),
        "approve_financial_decision": ToolContract(
            name="approve_financial_decision",
            category="financial_decision",
            is_mutation=True,
            risk_level="CRITICAL",
            input_schema={
                "proposal_id": FieldSpec("str", min_length=1, max_length=128),
                "amount": FieldSpec("float", min_value=0.0, max_value=10_000_000.0),
            },
            output_schema={"decision_id": FieldSpec("str"), "status": FieldSpec("str")},
            limits=ToolLimits(timeout_ms=4000, max_memory_mb=64, allow_network=False, max_cost=5.0),
            compensating_action="void_financial_decision",
        ),
        "update_security_policy": ToolContract(
            name="update_security_policy",
            category="security_policy_change",
            is_mutation=True,
            risk_level="CRITICAL",
            input_schema={
                "policy_id": FieldSpec("str", min_length=1, max_length=128),
                "version": FieldSpec("str", min_length=1, max_length=64),
            },
            output_schema={"policy_id": FieldSpec("str"), "status": FieldSpec("str")},
            limits=ToolLimits(timeout_ms=4000, max_memory_mb=64, allow_network=False, max_cost=1.0),
            compensating_action="rollback_policy_bundle",
        ),
    }


@dataclass
class ToolInvocationRequest:
    tenant_id: str
    agent_id: str
    tool_name: str
    arguments: Dict[str, Any]
    estimated_cost: float = 0.0
    idempotency_key: Optional[str] = None
    dry_run: bool = False
    policy_decision_id: Optional[str] = None
    human_approval_id: Optional[str] = None
    workflow_id: Optional[str] = None


ToolHandler = Callable[[ToolInvocationRequest], Dict[str, Any]]
RollbackHandler = Callable[[Dict[str, Any]], Dict[str, Any]]


class AutonomyToolExecutor:
    """Enforces autonomy profiles, schemas, SSRF/FS/shell blocks, idempotency, dry-run, dual control & audit."""

    def __init__(
        self,
        profiles: Optional[Dict[str, AgentAutonomyProfile]] = None,
        contracts: Optional[Dict[str, ToolContract]] = None,
        strict_approval_verification: bool = False,
    ):
        self.profiles = profiles if profiles is not None else default_agent_profiles()
        self.contracts = contracts if contracts is not None else default_tool_contracts()
        self.strict_approval_verification = strict_approval_verification
        self._lock = threading.RLock()
        self._handlers: Dict[str, ToolHandler] = {}
        self._rollback_handlers: Dict[str, RollbackHandler] = {}
        self._approvals: Dict[str, ApprovalRecord] = {}
        self._idempotency_cache: Dict[Tuple[str, str], Tuple[str, Dict[str, Any]]] = {}
        self._invocations: Dict[str, List[Dict[str, Any]]] = {}
        self._by_id: Dict[str, Dict[str, Any]] = {}
        self._rolled_back_ids: Dict[str, float] = {}
        self._budget_spent: Dict[Tuple[str, str], float] = {}
        self._call_counts: Dict[Tuple[str, str], int] = {}

    def register_handler(self, tool_name: str, handler: ToolHandler) -> None:
        with self._lock:
            self._handlers[tool_name] = handler

    def register_rollback_handler(self, tool_name: str, handler: RollbackHandler) -> None:
        with self._lock:
            self._rollback_handlers[tool_name] = handler

    def register_approval(self, record: ApprovalRecord) -> None:
        with self._lock:
            self._approvals[record.approval_id] = record

    def _verify_approval(
        self,
        approval_id: str,
        expected_kind: str,
        tenant_id: str,
        tool_name: str,
    ) -> bool:
        with self._lock:
            rec = self._approvals.get(approval_id)
        if rec is None:
            return not self.strict_approval_verification
        if rec.revoked or rec.expires_at <= time.time():
            return False
        if rec.kind != expected_kind or rec.tenant_id != tenant_id:
            return False
        if rec.tool_name not in ("*", tool_name):
            return False
        return True

    def _run_with_timeout(self, fn: Callable[[], Dict[str, Any]], timeout_ms: int, label: str) -> Dict[str, Any]:
        timeout_s = max(0.001, timeout_ms / 1000.0)
        pool = concurrent.futures.ThreadPoolExecutor(max_workers=1)
        future = pool.submit(fn)
        try:
            return future.result(timeout=timeout_s)
        except concurrent.futures.TimeoutError as exc:
            future.cancel()
            raise AutonomyViolationError(
                f"{label} exceeded timeout limit of {timeout_ms}ms.",
                status_code=504,
            ) from exc
        finally:
            pool.shutdown(wait=False, cancel_futures=True)

    def invoke(self, req: ToolInvocationRequest) -> Dict[str, Any]:
        started = time.time()
        invocation_id = f"inv_{uuid.uuid4().hex}"
        tenant_id = _clean_str(req.tenant_id) or ""
        agent_id = _clean_str(req.agent_id) or ""
        tool_name = _clean_str(req.tool_name) or ""
        idem_key = _clean_str(req.idempotency_key)
        policy_decision_id = _clean_str(req.policy_decision_id)
        human_approval_id = _clean_str(req.human_approval_id)
        workflow_id = _clean_str(req.workflow_id)

        if not tenant_id or not agent_id or not tool_name:
            return self._fail_record(req, invocation_id, started, "tenant_id, agent_id, and tool_name are required.", 400)

        # 1. Block arbitrary shell access unconditionally (tool name)
        if _is_blocked_shell_tool(tool_name):
            return self._fail_record(req, invocation_id, started, f"Arbitrary shell tool '{tool_name}' is prohibited.", 403)

        # 2. Require registered tool contract (default deny)
        contract = self.contracts.get(tool_name)
        if not contract:
            return self._fail_record(req, invocation_id, started, f"Tool '{tool_name}' has no registered contract (fail-closed).", 403)

        # 3. Require explicit agent autonomy profile (default deny)
        profile = self.profiles.get(agent_id)
        if not profile:
            return self._fail_record(req, invocation_id, started, f"Agent '{agent_id}' has no autonomy profile.", 403)

        # 4. Tenant and category boundaries
        if profile.allowed_tenants and tenant_id not in profile.allowed_tenants:
            return self._fail_record(req, invocation_id, started, f"Agent '{agent_id}' is not permitted for tenant '{tenant_id}'.", 403)
        if contract.allowed_tenants and tenant_id not in contract.allowed_tenants:
            return self._fail_record(req, invocation_id, started, f"Tool '{tool_name}' is not permitted for tenant '{tenant_id}'.", 403)
        if profile.allowed_categories and contract.category not in profile.allowed_categories:
            return self._fail_record(
                req,
                invocation_id,
                started,
                f"Agent '{agent_id}' is not permitted to invoke category '{contract.category}'.",
                403,
            )

        # 5. Enforce autonomy level rules
        risk_num = RISK_ORDER.get(contract.risk_level.upper(), 4)
        max_risk_num = RISK_ORDER.get(profile.max_risk_level.upper(), 1)
        if profile.level == AutonomyLevel.READ_ONLY and contract.is_mutation:
            return self._fail_record(req, invocation_id, started, f"READ_ONLY agent '{agent_id}' cannot run mutation tool '{tool_name}'.", 403)
        if profile.level in (AutonomyLevel.DRAFT_ONLY, AutonomyLevel.RECOMMENDATION) and contract.is_mutation and not req.dry_run:
            return self._fail_record(req, invocation_id, started, f"{profile.level.value} agent '{agent_id}' may only dry-run mutations.", 403)
        if profile.level == AutonomyLevel.FULLY_AUTOMATIC_EXECUTION and risk_num > RISK_ORDER["LOW"]:
            return self._fail_record(req, invocation_id, started, "FULLY_AUTOMATIC_EXECUTION is permitted only for LOW risk actions.", 403)
        if risk_num > max_risk_num:
            return self._fail_record(req, invocation_id, started, f"Tool risk '{contract.risk_level}' exceeds agent max_risk '{profile.max_risk_level}'.", 403)

        # 6. Enforce cost & bounded-execution limits
        if isinstance(req.estimated_cost, bool) or not isinstance(req.estimated_cost, (int, float)) or not math.isfinite(float(req.estimated_cost)):
            return self._fail_record(req, invocation_id, started, "Estimated cost must be a finite number.", 400)
        est_cost = float(req.estimated_cost)
        if est_cost < 0 or est_cost > contract.limits.max_cost or est_cost > profile.max_cost_per_call:
            return self._fail_record(req, invocation_id, started, f"Estimated cost {est_cost} exceeds tool/agent limit.", 403)

        budget_key = (tenant_id, agent_id)
        if not req.dry_run:
            with self._lock:
                spent = self._budget_spent.get(budget_key, 0.0)
                calls = self._call_counts.get(budget_key, 0)
            if profile.max_total_cost is not None and spent + est_cost > profile.max_total_cost:
                return self._fail_record(
                    req,
                    invocation_id,
                    started,
                    f"Cumulative cost {spent + est_cost} exceeds agent budget {profile.max_total_cost}.",
                    403,
                )
            if profile.max_calls is not None and calls + 1 > profile.max_calls:
                return self._fail_record(
                    req,
                    invocation_id,
                    started,
                    f"Agent '{agent_id}' exceeded max_calls limit ({profile.max_calls}).",
                    429,
                )

        # 7. Structural input schema, memory, shell-injection, SSRF, FS & resource boundary checks
        try:
            validate_struct_schema(req.arguments, contract.input_schema, f"input[{tool_name}]")
            _check_memory_limit(req.arguments, contract.limits.max_memory_mb, f"input[{tool_name}]")
            _scan_shell_injection(req.arguments)
            _scan_urls_and_paths(req.arguments, contract)
            _check_resource_tenant_boundary(tenant_id, req.arguments, contract)
        except AutonomyViolationError as exc:
            return self._fail_record(req, invocation_id, started, str(exc), exc.status_code)

        # 8. Dry-run support check
        if req.dry_run and not contract.supports_dry_run:
            return self._fail_record(req, invocation_id, started, f"Tool '{tool_name}' does not support dry-run execution.", 400)

        # 9. Human approval & two-control enforcement for high-risk actions
        requires_dual_control = contract.category in HIGH_RISK_CATEGORIES or risk_num >= RISK_ORDER["HIGH"]
        if not req.dry_run:
            if profile.level == AutonomyLevel.HUMAN_APPROVED_EXECUTION and contract.is_mutation:
                if not human_approval_id and not (requires_dual_control and workflow_id):
                    return self._fail_record(
                        req,
                        invocation_id,
                        started,
                        f"HUMAN_APPROVED_EXECUTION agent '{agent_id}' requires human_approval_id for mutation '{tool_name}'.",
                        403,
                    )
            if requires_dual_control:
                has_policy = bool(policy_decision_id) and self._verify_approval(
                    policy_decision_id, "policy", tenant_id, tool_name
                )
                has_human = bool(human_approval_id) and self._verify_approval(
                    human_approval_id, "human", tenant_id, tool_name
                )
                has_workflow = bool(workflow_id) and self._verify_approval(
                    workflow_id, "workflow", tenant_id, tool_name
                )
                if not (has_policy and (has_human or has_workflow)):
                    return self._fail_record(
                        req,
                        invocation_id,
                        started,
                        "High-risk action requires two controls: (1) policy_decision_id and (2) human_approval_id or workflow_id.",
                        403,
                    )

        # 10. Require idempotency key for mutations (with conflict detection)
        fingerprint = hashlib.sha256(_canonical_json({"tool": tool_name, "args": req.arguments}).encode("utf-8")).hexdigest()
        if contract.is_mutation and not req.dry_run:
            if not idem_key:
                return self._fail_record(req, invocation_id, started, "Mutations require an idempotency_key.", 400)
            cache_key = (tenant_id, idem_key)
            with self._lock:
                existing = self._idempotency_cache.get(cache_key)
                if existing is not None:
                    cached_fp, cached_rec = existing
                    if cached_fp != fingerprint:
                        return self._fail_record(
                            req,
                            invocation_id,
                            started,
                            f"Idempotency key '{idem_key}' was already used with different tool/arguments.",
                            409,
                        )
                    replay = copy.deepcopy(cached_rec)
                    replay["idempotent_replay"] = True
                    return replay

        # 11. Dry-run support (no state mutation)
        if req.dry_run:
            record = {
                "invocation_id": invocation_id,
                "status": "DRY_RUN_VALID",
                "dry_run": True,
                "tenant_id": tenant_id,
                "agent_id": agent_id,
                "autonomy_level": profile.level.value,
                "risk_level": contract.risk_level,
                "requires_dual_control": requires_dual_control,
                "tool_name": tool_name,
                "arguments": copy.deepcopy(req.arguments),
                "estimated_cost": est_cost,
                "limits": contract.limits.__dict__.copy(),
                "compensating_action": contract.compensating_action,
                "duration_ms": round((time.time() - started) * 1000.0, 2),
                "timestamp": started,
            }
            self._record(tenant_id, record)
            return copy.deepcopy(record)

        # 12. Execute handler (or typed simulation) under timeout guard
        try:
            with self._lock:
                handler = self._handlers.get(tool_name)
            if handler is not None:
                result = self._run_with_timeout(lambda: handler(req), contract.limits.timeout_ms, f"tool[{tool_name}]")
            else:
                result = self._simulate_result(tool_name, req.arguments)
            validate_struct_schema(result, contract.output_schema, f"output[{tool_name}]")
            _check_memory_limit(result, contract.limits.max_memory_mb, f"output[{tool_name}]")
        except AutonomyViolationError as exc:
            return self._fail_record(req, invocation_id, started, str(exc), exc.status_code)
        except Exception as exc:
            return self._fail_record(req, invocation_id, started, f"Tool execution error: {exc}", 500)

        record = {
            "invocation_id": invocation_id,
            "status": "EXECUTED",
            "dry_run": False,
            "tenant_id": tenant_id,
            "agent_id": agent_id,
            "autonomy_level": profile.level.value,
            "risk_level": contract.risk_level,
            "requires_dual_control": requires_dual_control,
            "tool_name": tool_name,
            "arguments": copy.deepcopy(req.arguments),
            "result": copy.deepcopy(result),
            "estimated_cost": est_cost,
            "idempotency_key": idem_key,
            "policy_decision_id": policy_decision_id,
            "human_approval_id": human_approval_id,
            "workflow_id": workflow_id,
            "limits": contract.limits.__dict__.copy(),
            "compensating_action": contract.compensating_action,
            "rolled_back": False,
            "duration_ms": round((time.time() - started) * 1000.0, 2),
            "timestamp": started,
        }
        self._record(tenant_id, record)
        with self._lock:
            self._budget_spent[budget_key] = self._budget_spent.get(budget_key, 0.0) + est_cost
            self._call_counts[budget_key] = self._call_counts.get(budget_key, 0) + 1
            if contract.is_mutation and idem_key:
                self._idempotency_cache[(tenant_id, idem_key)] = (fingerprint, copy.deepcopy(record))
        return copy.deepcopy(record)

    @staticmethod
    def _simulate_result(tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        if tool_name == "read_document":
            return {"content": f"sanitized:{arguments['resource_id']}", "status": "ok"}
        if tool_name == "fetch_public_api":
            return {"status": "approved", "url": arguments["url"]}
        if tool_name == "update_ticket":
            return {"ticket_id": arguments["ticket_id"], "status": arguments["status"]}
        if tool_name == "transfer_funds":
            return {"transaction_id": f"tx_{uuid.uuid4().hex[:12]}", "status": "EXECUTED"}
        if tool_name == "delete_data":
            return {"deleted": True, "resource_id": arguments["resource_id"]}
        if tool_name == "change_permissions":
            return {"principal_id": arguments["principal_id"], "status": "UPDATED"}
        if tool_name == "deploy_production":
            return {"deployment_id": f"dep_{uuid.uuid4().hex[:12]}", "status": "DEPLOYED"}
        if tool_name == "send_email":
            return {"message_id": f"msg_{uuid.uuid4().hex[:12]}", "status": "QUEUED"}
        if tool_name in ("record_medical_decision", "issue_legal_decision", "approve_financial_decision"):
            return {"decision_id": f"dec_{uuid.uuid4().hex[:12]}", "status": "RECORDED"}
        if tool_name == "update_security_policy":
            return {"policy_id": arguments["policy_id"], "status": "UPDATED"}
        return {"status": "ok"}

    def rollback(self, tenant_id: str, invocation_id: str) -> Dict[str, Any]:
        with self._lock:
            rec = self._by_id.get(invocation_id)
            if not rec or rec["tenant_id"] != tenant_id:
                raise AutonomyViolationError("Invocation not found for tenant.", status_code=404)
            if rec.get("status") != "EXECUTED":
                raise AutonomyViolationError("Only EXECUTED invocations can be rolled back.", status_code=400)
            if not rec.get("compensating_action"):
                raise AutonomyViolationError("No compensating action defined for this invocation.", status_code=400)
            if invocation_id in self._rolled_back_ids:
                raise AutonomyViolationError("Invocation has already been rolled back.", status_code=409)
            tool_name = rec["tool_name"]
            rb_handler = self._rollback_handlers.get(tool_name)
            contract = self.contracts.get(tool_name)
            snapshot = copy.deepcopy(rec)

        rb_output: Dict[str, Any] = {"status": "ROLLED_BACK"}
        if rb_handler is not None:
            timeout_ms = contract.limits.timeout_ms if contract else 5000
            rb_output = self._run_with_timeout(lambda: rb_handler(snapshot), timeout_ms, f"rollback[{tool_name}]")

        ts = time.time()
        with self._lock:
            self._rolled_back_ids[invocation_id] = ts

        rb_audit = {
            "invocation_id": f"rb_{uuid.uuid4().hex}",
            "target_invocation_id": invocation_id,
            "status": "ROLLBACK",
            "tenant_id": tenant_id,
            "agent_id": snapshot["agent_id"],
            "tool_name": tool_name,
            "compensating_action": snapshot["compensating_action"],
            "result": copy.deepcopy(rb_output),
            "timestamp": ts,
        }
        self._record(tenant_id, rb_audit)
        return {
            "rolled_back": True,
            "invocation_id": invocation_id,
            "compensating_action": snapshot["compensating_action"],
            "tenant_id": tenant_id,
            "result": rb_output,
        }

    def get_invocation(self, tenant_id: str, invocation_id: str) -> Dict[str, Any]:
        with self._lock:
            rec = self._by_id.get(invocation_id)
            if not rec or rec["tenant_id"] != tenant_id:
                raise AutonomyViolationError("Invocation not found for tenant.", status_code=404)
            out = copy.deepcopy(rec)
            if invocation_id in self._rolled_back_ids:
                out["rolled_back"] = True
                out["rollback_timestamp"] = self._rolled_back_ids[invocation_id]
            return out

    def list_invocations(self, tenant_id: str) -> List[Dict[str, Any]]:
        with self._lock:
            return [copy.deepcopy(r) for r in self._invocations.get(tenant_id, [])]

    def verify_audit_chain(self, tenant_id: str) -> bool:
        with self._lock:
            records = self._invocations.get(tenant_id, [])
            prev_hash = "0" * 64
            for rec in records:
                expected = _compute_record_hash(rec, prev_hash)
                if rec.get("prev_hash") != prev_hash or rec.get("record_hash") != expected:
                    return False
                prev_hash = expected
            return True

    def _record(self, tenant_id: str, record: Dict[str, Any]) -> None:
        with self._lock:
            chain = self._invocations.setdefault(tenant_id, [])
            prev_hash = chain[-1]["record_hash"] if chain else "0" * 64
            record["prev_hash"] = prev_hash
            record["record_hash"] = _compute_record_hash(record, prev_hash)
            chain.append(record)
            self._by_id[record["invocation_id"]] = record

    def _fail_record(
        self,
        req: ToolInvocationRequest,
        invocation_id: str,
        started: float,
        reason: str,
        status_code: int,
    ) -> Dict[str, Any]:
        rec = {
            "invocation_id": invocation_id,
            "status": "DENIED",
            "reason": reason,
            "tenant_id": req.tenant_id,
            "agent_id": req.agent_id,
            "tool_name": req.tool_name,
            "arguments": copy.deepcopy(req.arguments),
            "dry_run": req.dry_run,
            "duration_ms": round((time.time() - started) * 1000.0, 2),
            "timestamp": started,
        }
        self._record(req.tenant_id, rec)
        raise AutonomyViolationError(reason, status_code=status_code)
