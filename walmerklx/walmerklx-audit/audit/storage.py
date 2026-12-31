"""External Merkle root anchoring sinks and WORM immutable object storage."""

from __future__ import annotations

import hashlib
import json
import os
import stat
import time
import urllib.request
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from .merkle import canonical_json_bytes


@dataclass(frozen=True)
class AnchorReceipt:
    anchor_id: str
    sink_type: str
    destination: str
    tenant_id: str
    batch_id: str
    merkle_root: str
    anchored_at: float
    anchored_at_iso: str
    checksum_sha256: str
    external_ref: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class ExternalAnchorSink:
    """Publishes Merkle roots outside the primary audit database."""

    sink_type: str = "abstract"

    def publish(self, anchor_payload: Dict[str, Any]) -> AnchorReceipt:
        raise NotImplementedError

    def verify_receipt(self, receipt: Dict[str, Any], expected_root: str) -> bool:
        raise NotImplementedError


class FileSystemAnchorSink(ExternalAnchorSink):
    """Writes immutable anchor proofs to an append-only external directory (O_CREAT | O_EXCL)."""

    sink_type = "filesystem_worm"

    def __init__(self, anchor_dir: str) -> None:
        self.anchor_dir = os.path.abspath(anchor_dir)
        os.makedirs(self.anchor_dir, exist_ok=True)

    def _anchor_path(self, anchor_id: str) -> str:
        safe_id = "".join(c for c in anchor_id if c.isalnum() or c in ("-", "_", "."))
        return os.path.join(self.anchor_dir, f"{safe_id}.anchor.json")

    def publish(self, anchor_payload: Dict[str, Any]) -> AnchorReceipt:
        anchor_id = str(anchor_payload["anchor_id"])
        raw = canonical_json_bytes(anchor_payload)
        checksum = hashlib.sha256(raw).hexdigest()
        target = self._anchor_path(anchor_id)

        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        if hasattr(os, "O_BINARY"):
            flags |= os.O_BINARY
        fd = os.open(target, flags, 0o444)
        try:
            os.write(fd, raw)
            os.fsync(fd)
        finally:
            os.close(fd)

        try:
            os.chmod(target, stat.S_IREAD)
        except OSError:
            pass

        now = time.time()
        return AnchorReceipt(
            anchor_id=anchor_id,
            sink_type=self.sink_type,
            destination=self.anchor_dir,
            tenant_id=str(anchor_payload["tenant_id"]),
            batch_id=str(anchor_payload["batch_id"]),
            merkle_root=str(anchor_payload["merkle_root"]),
            anchored_at=now,
            anchored_at_iso=datetime.fromtimestamp(now, tz=timezone.utc).isoformat(),
            checksum_sha256=checksum,
            external_ref=target,
        )

    def verify_receipt(self, receipt: Dict[str, Any], expected_root: str) -> bool:
        ref = str(receipt.get("external_ref", ""))
        if not ref or not os.path.exists(ref):
            return False
        try:
            with open(ref, "rb") as f:
                raw = f.read()
            if hashlib.sha256(raw).hexdigest() != receipt.get("checksum_sha256"):
                return False
            data = json.loads(raw.decode("utf-8"))
            return data.get("merkle_root") == expected_root
        except (OSError, ValueError):
            return False


_BLOCKED_WEBHOOK_HOSTS = frozenset({
    "localhost",
    "metadata.google.internal",
    "metadata.goog",
    "metadata.azure.com",
    "metadata.aws.internal",
    "169.254.169.254",
    "169.254.170.2",
    "100.100.100.200",
})


def validate_webhook_url(endpoint_url: str, *, allow_http: bool = False) -> str:
    """Validate an external anchor webhook URL against scheme and SSRF bypasses."""
    import ipaddress
    from urllib.parse import urlparse

    if not endpoint_url or not isinstance(endpoint_url, str):
        raise ValueError("Webhook endpoint URL must be a non-empty string")
    parsed = urlparse(endpoint_url.strip())
    allowed_schemes = ("https", "http") if allow_http else ("https",)
    if parsed.scheme.lower() not in allowed_schemes:
        raise ValueError(f"Disallowed webhook URL scheme '{parsed.scheme}'; expected {allowed_schemes}")
    if parsed.username or parsed.password:
        raise ValueError("Webhook URL must not contain embedded credentials")
    host = (parsed.hostname or "").strip().rstrip(".").lower()
    if not host:
        raise ValueError("Webhook URL must include a valid hostname")
    if host in _BLOCKED_WEBHOOK_HOSTS or host.endswith(".localhost") or host.endswith(".local"):
        raise ValueError(f"Blocked webhook host '{host}'")
    try:
        ip = ipaddress.ip_address(host)
        if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
            ip = ip.ipv4_mapped
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified:
            raise ValueError(f"Blocked non-public webhook IP '{host}'")
    except ValueError as exc:
        if str(exc).startswith("Blocked"):
            raise
    return endpoint_url.strip()


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Fail-closed redirect handler to prevent SSRF via 3xx redirects."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[override]
        raise ValueError(f"Refusing HTTP {code} redirect from anchor webhook to {newurl}")


class WebhookAnchorSink(ExternalAnchorSink):
    """Publishes Merkle roots to an external transparency log / RFC 3161 relay over HTTPS."""

    sink_type = "webhook"

    def __init__(
        self,
        endpoint_url: str,
        *,
        auth_token: Optional[str] = None,
        timeout_s: float = 5.0,
        allow_http: bool = False,
    ) -> None:
        self.endpoint_url = validate_webhook_url(endpoint_url, allow_http=allow_http)
        self.auth_token = auth_token
        self.timeout_s = timeout_s
        self.allow_http = allow_http

    def publish(self, anchor_payload: Dict[str, Any]) -> AnchorReceipt:
        validated_url = validate_webhook_url(self.endpoint_url, allow_http=self.allow_http)
        raw = canonical_json_bytes(anchor_payload)
        checksum = hashlib.sha256(raw).hexdigest()
        headers = {"Content-Type": "application/json", "X-Walmerklx-Checksum-SHA256": checksum}
        if self.auth_token:
            headers["Authorization"] = f"Bearer {self.auth_token}"
        req = urllib.request.Request(validated_url, data=raw, headers=headers, method="POST")
        opener = urllib.request.build_opener(_NoRedirectHandler())
        with opener.open(req, timeout=self.timeout_s) as resp:
            status = getattr(resp, "status", 200)
            body = resp.read().decode("utf-8", errors="replace")
            if status >= 300:
                raise RuntimeError(f"Anchor webhook returned HTTP {status}: {body}")
        now = time.time()
        return AnchorReceipt(
            anchor_id=str(anchor_payload["anchor_id"]),
            sink_type=self.sink_type,
            destination=validated_url,
            tenant_id=str(anchor_payload["tenant_id"]),
            batch_id=str(anchor_payload["batch_id"]),
            merkle_root=str(anchor_payload["merkle_root"]),
            anchored_at=now,
            anchored_at_iso=datetime.fromtimestamp(now, tz=timezone.utc).isoformat(),
            checksum_sha256=checksum,
            external_ref=validated_url,
        )

    def verify_receipt(self, receipt: Dict[str, Any], expected_root: str) -> bool:
        return receipt.get("merkle_root") == expected_root and bool(receipt.get("checksum_sha256"))


class InMemoryAnchorSink(ExternalAnchorSink):
    """In-memory anchor sink for tests and local verification."""

    sink_type = "memory"

    def __init__(self) -> None:
        self.records: Dict[str, Dict[str, Any]] = {}

    def publish(self, anchor_payload: Dict[str, Any]) -> AnchorReceipt:
        anchor_id = str(anchor_payload["anchor_id"])
        if anchor_id in self.records:
            raise FileExistsError(f"Anchor '{anchor_id}' already exists (immutable).")
        raw = canonical_json_bytes(anchor_payload)
        checksum = hashlib.sha256(raw).hexdigest()
        self.records[anchor_id] = json.loads(raw.decode("utf-8"))
        now = time.time()
        return AnchorReceipt(
            anchor_id=anchor_id,
            sink_type=self.sink_type,
            destination="memory://anchors",
            tenant_id=str(anchor_payload["tenant_id"]),
            batch_id=str(anchor_payload["batch_id"]),
            merkle_root=str(anchor_payload["merkle_root"]),
            anchored_at=now,
            anchored_at_iso=datetime.fromtimestamp(now, tz=timezone.utc).isoformat(),
            checksum_sha256=checksum,
            external_ref=f"memory://anchors/{anchor_id}",
        )

    def verify_receipt(self, receipt: Dict[str, Any], expected_root: str) -> bool:
        rec = self.records.get(str(receipt.get("anchor_id", "")))
        if not rec:
            return False
        return rec.get("merkle_root") == expected_root


@dataclass(frozen=True)
class WormObjectMetadata:
    object_key: str
    sha256: str
    size_bytes: int
    retention_mode: str  # COMPLIANCE | GOVERNANCE
    retain_until: float
    retain_until_iso: str
    legal_hold: bool
    created_at: float
    s3_object_lock_headers: Dict[str, str]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class ImmutableObjectStore:
    """WORM object storage interface compatible with S3 Object Lock semantics."""

    def put_object(
        self,
        key: str,
        data: bytes,
        *,
        retention_days: int = 2555,
        retention_mode: str = "COMPLIANCE",
        legal_hold: bool = False,
    ) -> WormObjectMetadata:
        raise NotImplementedError

    def get_object(self, key: str) -> bytes:
        raise NotImplementedError

    def get_metadata(self, key: str) -> WormObjectMetadata:
        raise NotImplementedError

    def set_legal_hold(self, key: str, enabled: bool) -> WormObjectMetadata:
        raise NotImplementedError

    def delete_object(self, key: str, *, force_governance_bypass: bool = False) -> bool:
        raise NotImplementedError

    def list_objects(self, prefix: str = "") -> List[WormObjectMetadata]:
        raise NotImplementedError


class LocalWORMObjectStore(ImmutableObjectStore):
    """Filesystem-backed WORM store enforcing create-exclusive writes, retention locks, and legal holds."""

    def __init__(self, root_dir: str) -> None:
        self.root_dir = os.path.abspath(root_dir)
        os.makedirs(self.root_dir, exist_ok=True)

    def _safe_path(self, key: str) -> str:
        rel = key.lstrip("/\\").replace("\\", "/")
        parts = [p for p in rel.split("/") if p and p not in (".", "..")]
        if not parts:
            raise ValueError(f"Invalid object key: '{key}'")
        full = os.path.abspath(os.path.join(self.root_dir, *parts))
        if not full.startswith(self.root_dir + os.sep) and full != self.root_dir:
            raise ValueError(f"Path traversal blocked for key: '{key}'")
        return full

    def _meta_path(self, obj_path: str) -> str:
        return f"{obj_path}.lock.json"

    def put_object(
        self,
        key: str,
        data: bytes,
        *,
        retention_days: int = 2555,
        retention_mode: str = "COMPLIANCE",
        legal_hold: bool = False,
    ) -> WormObjectMetadata:
        mode = retention_mode.upper()
        if mode not in ("COMPLIANCE", "GOVERNANCE"):
            raise ValueError(f"Invalid retention_mode '{retention_mode}'. Use COMPLIANCE or GOVERNANCE.")

        obj_path = self._safe_path(key)
        meta_path = self._meta_path(obj_path)
        os.makedirs(os.path.dirname(obj_path), exist_ok=True)

        if os.path.exists(obj_path):
            raise FileExistsError(f"Immutable object '{key}' already exists and cannot be overwritten.")

        now = time.time()
        retain_until = now + max(1, int(retention_days)) * 86400.0
        retain_until_iso = datetime.fromtimestamp(retain_until, tz=timezone.utc).isoformat()
        digest = hashlib.sha256(data).hexdigest()

        meta = WormObjectMetadata(
            object_key=key,
            sha256=digest,
            size_bytes=len(data),
            retention_mode=mode,
            retain_until=retain_until,
            retain_until_iso=retain_until_iso,
            legal_hold=bool(legal_hold),
            created_at=now,
            s3_object_lock_headers={
                "x-amz-object-lock-mode": mode,
                "x-amz-object-lock-retain-until-date": retain_until_iso,
                "x-amz-object-lock-legal-hold": "ON" if legal_hold else "OFF",
            },
        )

        # Create-exclusive write prevents race overwrites
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        if hasattr(os, "O_BINARY"):
            flags |= os.O_BINARY
        fd = os.open(obj_path, flags, 0o444)
        try:
            os.write(fd, data)
            os.fsync(fd)
        finally:
            os.close(fd)

        try:
            os.chmod(obj_path, stat.S_IREAD)
        except OSError:
            pass

        with open(meta_path, "wb") as f:
            f.write(canonical_json_bytes(meta.to_dict()))
            f.flush()
            os.fsync(f.fileno())

        return meta

    def get_object(self, key: str) -> bytes:
        obj_path = self._safe_path(key)
        with open(obj_path, "rb") as f:
            data = f.read()
        meta = self.get_metadata(key)
        if hashlib.sha256(data).hexdigest() != meta.sha256:
            raise ValueError(f"WORM object integrity check failed for '{key}'.")
        return data

    def get_metadata(self, key: str) -> WormObjectMetadata:
        obj_path = self._safe_path(key)
        meta_path = self._meta_path(obj_path)
        with open(meta_path, "rb") as f:
            raw = json.loads(f.read().decode("utf-8"))
        return WormObjectMetadata(**raw)

    def set_legal_hold(self, key: str, enabled: bool) -> WormObjectMetadata:
        obj_path = self._safe_path(key)
        meta_path = self._meta_path(obj_path)
        meta = self.get_metadata(key)
        updated_headers = dict(meta.s3_object_lock_headers)
        updated_headers["x-amz-object-lock-legal-hold"] = "ON" if enabled else "OFF"
        updated = WormObjectMetadata(
            object_key=meta.object_key,
            sha256=meta.sha256,
            size_bytes=meta.size_bytes,
            retention_mode=meta.retention_mode,
            retain_until=meta.retain_until,
            retain_until_iso=meta.retain_until_iso,
            legal_hold=bool(enabled),
            created_at=meta.created_at,
            s3_object_lock_headers=updated_headers,
        )
        with open(meta_path, "wb") as f:
            f.write(canonical_json_bytes(updated.to_dict()))
            f.flush()
            os.fsync(f.fileno())
        return updated

    def delete_object(self, key: str, *, force_governance_bypass: bool = False) -> bool:
        meta = self.get_metadata(key)
        if meta.legal_hold:
            raise PermissionError(f"Object '{key}' is under active legal hold and cannot be deleted.")
        now = time.time()
        if now < meta.retain_until:
            if meta.retention_mode == "COMPLIANCE" or not force_governance_bypass:
                raise PermissionError(
                    f"Object '{key}' is locked under {meta.retention_mode} retention until {meta.retain_until_iso}."
                )
        obj_path = self._safe_path(key)
        meta_path = self._meta_path(obj_path)
        try:
            os.chmod(obj_path, stat.S_IWRITE | stat.S_IREAD)
        except OSError:
            pass
        os.remove(obj_path)
        os.remove(meta_path)
        return True

    def list_objects(self, prefix: str = "") -> List[WormObjectMetadata]:
        out: List[WormObjectMetadata] = []
        norm_prefix = prefix.lstrip("/\\").replace("\\", "/")
        for dirpath, _, filenames in os.walk(self.root_dir):
            for name in filenames:
                if not name.endswith(".lock.json"):
                    continue
                meta_path = os.path.join(dirpath, name)
                with open(meta_path, "rb") as f:
                    meta = WormObjectMetadata(**json.loads(f.read().decode("utf-8")))
                if not norm_prefix or meta.object_key.startswith(norm_prefix):
                    out.append(meta)
        out.sort(key=lambda m: m.created_at)
        return out
