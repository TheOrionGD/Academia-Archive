"""Audit log exporters: JSONL, CEF, LEEF, OCSF v1.1, and RFC 5424 Syslog."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, Tuple

SUPPORTED_EXPORT_FORMATS: Tuple[str, ...] = ("jsonl", "cef", "leef", "ocsf", "syslog")


def _esc_cef_header(value: Any) -> str:
    return str(value or "").replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def _esc_cef_ext(value: Any) -> str:
    return (
        str(value or "")
        .replace("\\", "\\\\")
        .replace("=", "\\=")
        .replace("\r", " ")
        .replace("\n", " ")
    )


def _esc_leef_val(value: Any) -> str:
    return str(value or "").replace("\t", " ").replace("\r", " ").replace("\n", " ")


def _esc_sd_val(value: Any) -> str:
    return (
        str(value or "")
        .replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("]", "\\]")
        .replace("\r", " ")
        .replace("\n", " ")
    )


def _iso_time(record: Dict[str, Any]) -> str:
    if record.get("timestamp_iso"):
        return str(record["timestamp_iso"])
    ts = float(record.get("timestamp", 0.0))
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()


def _severity_score(record: Dict[str, Any]) -> int:
    decision = str(record.get("policy_decision", "")).upper()
    outcome = str((record.get("outcome") or {}).get("status", "")).upper()
    if decision == "DENY" or outcome in {"DENIED", "BLOCKED", "ERROR", "FAILED"}:
        return 8
    if decision == "REQUIRE_APPROVAL" or outcome == "PENDING_APPROVAL":
        return 5
    return 3


def to_jsonl(events: Iterable[Dict[str, Any]]) -> str:
    return "\n".join(json.dumps(ev, sort_keys=True, separators=(",", ":"), ensure_ascii=False) for ev in events)


def to_cef(events: Iterable[Dict[str, Any]]) -> str:
    """ArcSight Common Event Format (CEF:0)."""
    lines = []
    for ev in events:
        sev = _severity_score(ev)
        ev_type = _esc_cef_header(ev.get("event_type", "AUDIT_EVENT"))
        summary = _esc_cef_header(ev.get("summary") or ev.get("action") or ev_type)
        initiator = ev.get("initiator") or {}
        model = ev.get("model") or {}
        outcome = ev.get("outcome") or {}
        human_approval = ev.get("human_approval") or {}
        ext_pairs = {
            "rt": _iso_time(ev),
            "externalId": ev.get("event_id", ""),
            "cs1Label": "tenantId",
            "cs1": ev.get("tenant_id", ""),
            "cs2Label": "agentId",
            "cs2": ev.get("agent_id", ""),
            "cs3Label": "policyId",
            "cs3": ev.get("policy_id", ""),
            "cs4Label": "policyDecision",
            "cs4": ev.get("policy_decision", ""),
            "cs5Label": "eventHash",
            "cs5": ev.get("hash", ""),
            "cs6Label": "modelId",
            "cs6": model.get("model_id", ""),
            "suser": initiator.get("user_id") or ev.get("actor", ""),
            "act": ev.get("action", ""),
            "outcome": outcome.get("status", ""),
            "requestId": ev.get("request_id", ""),
            "tools": ",".join(t.get("name", str(t)) if isinstance(t, dict) else str(t) for t in (ev.get("tools_called") or [])),
            "approver": human_approval.get("approver_id", ""),
        }
        ext = " ".join(f"{k}={_esc_cef_ext(v)}" for k, v in ext_pairs.items() if v != "")
        lines.append(f"CEF:0|Walmerklx|AuditLedger|2.0|{ev_type}|{summary}|{sev}|{ext}")
    return "\n".join(lines)


def to_leef(events: Iterable[Dict[str, Any]]) -> str:
    """IBM QRadar Log Event Extended Format (LEEF:2.0)."""
    lines = []
    for ev in events:
        ev_type = _esc_cef_header(ev.get("event_type", "AUDIT_EVENT"))
        initiator = ev.get("initiator") or {}
        model = ev.get("model") or {}
        outcome = ev.get("outcome") or {}
        attrs = {
            "devTime": _iso_time(ev),
            "sev": _severity_score(ev),
            "tenantId": ev.get("tenant_id", ""),
            "eventId": ev.get("event_id", ""),
            "requestId": ev.get("request_id", ""),
            "usrName": initiator.get("user_id") or ev.get("actor", ""),
            "agentId": ev.get("agent_id", ""),
            "policyId": ev.get("policy_id", ""),
            "policyDecision": ev.get("policy_decision", ""),
            "action": ev.get("action", ""),
            "modelId": model.get("model_id", ""),
            "outcome": outcome.get("status", ""),
            "hash": ev.get("hash", ""),
        }
        body = "\t".join(f"{k}={_esc_leef_val(v)}" for k, v in attrs.items() if v != "")
        lines.append(f"LEEF:2.0|Walmerklx|AuditLedger|2.0|{ev_type}|\\t|{body}")
    return "\n".join(lines)


def to_ocsf(events: Iterable[Dict[str, Any]]) -> str:
    """Open Cybersecurity Schema Framework (OCSF v1.1) JSONL (class_uid 6003: API Activity / Audit)."""
    lines = []
    for ev in events:
        initiator = ev.get("initiator") or {}
        model = ev.get("model") or {}
        outcome = ev.get("outcome") or {}
        data_exposed = ev.get("data_exposed") or {}
        human_approval = ev.get("human_approval") or {}
        sev_id = 4 if _severity_score(ev) >= 8 else (2 if _severity_score(ev) >= 5 else 1)
        doc = {
            "class_uid": 6003,
            "class_name": "API Activity",
            "category_uid": 6,
            "category_name": "Application Activity",
            "activity_id": 99,
            "activity_name": ev.get("event_type", "AUDIT_EVENT"),
            "severity_id": sev_id,
            "time": int(float(ev.get("timestamp", 0.0)) * 1000),
            "time_dt": _iso_time(ev),
            "status": outcome.get("status", "UNKNOWN"),
            "message": ev.get("summary") or ev.get("action") or ev.get("event_type", ""),
            "metadata": {
                "version": "1.1.0",
                "product": {"vendor_name": "Walmerklx", "name": "AuditLedger", "version": "2.0"},
                "tenant_uid": ev.get("tenant_id", ""),
                "uid": ev.get("event_id", ""),
                "correlation_uid": ev.get("request_id", ""),
                "labels": ["append_only", "hash_chained"],
            },
            "actor": {
                "user": {"uid": initiator.get("user_id") or ev.get("actor", ""), "type": initiator.get("role", "")},
                "app_name": ev.get("agent_id", ""),
            },
            "api": {
                "operation": ev.get("action", ""),
                "service": {"name": ev.get("source", "walmerklx")},
                "response": {"code": outcome.get("http_status")},
            },
            "unmapped": {
                "policy_id": ev.get("policy_id", ""),
                "policy_version": ev.get("policy_version", ""),
                "policy_decision": ev.get("policy_decision", ""),
                "tools_called": ev.get("tools_called", []),
                "model": model,
                "data_exposed": data_exposed,
                "human_approval": human_approval,
                "seq": ev.get("seq"),
                "prev_hash": ev.get("prev_hash"),
                "hash": ev.get("hash"),
            },
        }
        lines.append(json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False))
    return "\n".join(lines)


def to_syslog(events: Iterable[Dict[str, Any]]) -> str:
    """RFC 5424 structured syslog format (facility=10 security/auth, severity mapped)."""
    lines = []
    for ev in events:
        sev = _severity_score(ev)
        rfc_sev = 3 if sev >= 8 else (4 if sev >= 5 else 6)
        pri = 10 * 8 + rfc_sev
        ts = _iso_time(ev)
        msg_id = _esc_sd_val(ev.get("event_type", "AUDIT"))
        sd_params = [
            f'tenant="{_esc_sd_val(ev.get("tenant_id", ""))}"',
            f'eventId="{_esc_sd_val(ev.get("event_id", ""))}"',
            f'requestId="{_esc_sd_val(ev.get("request_id", ""))}"',
            f'agent="{_esc_sd_val(ev.get("agent_id", ""))}"',
            f'policy="{_esc_sd_val(ev.get("policy_id", ""))}"',
            f'decision="{_esc_sd_val(ev.get("policy_decision", ""))}"',
            f'hash="{_esc_sd_val(ev.get("hash", ""))}"',
        ]
        sd = f'[walmerklx@58492 {" ".join(sd_params)}]'
        msg = ev.get("summary") or f'{ev.get("action", "")} outcome={(ev.get("outcome") or {}).get("status", "")}'
        lines.append(f"<{pri}>1 {ts} walmerklx-audit audit 1 {msg_id} {sd} {msg}")
    return "\n".join(lines)


def export_events(events: Iterable[Dict[str, Any]], fmt: str = "jsonl") -> Tuple[str, str]:
    """Export events in the requested format. Returns (media_type, payload)."""
    normalized = fmt.strip().lower()
    if normalized == "jsonl":
        return "application/x-ndjson", to_jsonl(events)
    if normalized == "cef":
        return "text/plain; charset=utf-8", to_cef(events)
    if normalized == "leef":
        return "text/plain; charset=utf-8", to_leef(events)
    if normalized == "ocsf":
        return "application/x-ndjson", to_ocsf(events)
    if normalized == "syslog":
        return "text/plain; charset=utf-8", to_syslog(events)
    raise ValueError(f"Unsupported export format '{fmt}'. Supported: {', '.join(SUPPORTED_EXPORT_FORMATS)}.")
