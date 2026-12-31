"""Production data architecture contract, validation, migrations, and lifecycle helpers.

Enforces the canonical Walmerklx datastore split:
  - PostgreSQL for transactional state (with RLS tenant isolation).
  - Object storage with retention lock (WORM) for audit artifacts.
  - Redis for short-lived rate limits and distributed locks.
  - Kafka, NATS, or a managed queue for durable event delivery.
  - OpenSearch, Loki, or a managed SIEM for operational logs.
  - Optional MongoDB only when a clearly defined document workload justifies it.

SQLite is permitted for local development and tests only; production
configuration validation fails closed if SQLite or unencrypted transport
is configured.
"""

from __future__ import annotations

import hashlib
import os
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Dict, List, Mapping, Optional, Tuple
from urllib.parse import parse_qs, urlparse

_TRUE_VALUES = ("1", "true", "yes", "on")
_VALID_PG_SSLMODES = frozenset({"require", "verify-ca", "verify-full"})
_VALID_EVENT_BUS_SCHEMES = frozenset({"kafka+ssl", "redpanda+ssl", "nats+tls", "tls", "amqps", "sqs", "pubsub"})
_DEV_EVENT_BUS_SCHEMES = _VALID_EVENT_BUS_SCHEMES | frozenset({"kafka", "redpanda", "nats"})
_LOCAL_INFRA_HOSTS = frozenset({"localhost", "127.0.0.1", "0.0.0.0", "::1", "redis", "redpanda", "kafka", "nats", "opensearch"})
_VALID_WORM_MODES = frozenset({"COMPLIANCE", "GOVERNANCE"})
_TENANT_ID_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._:-]{0,127}$")


class DataStoreRole(str, Enum):
    TRANSACTIONAL_STATE = "transactional_state"
    AUDIT_ARTIFACTS = "audit_artifacts"
    EPHEMERAL_COORDINATION = "ephemeral_coordination"
    DURABLE_EVENTS = "durable_events"
    OPERATIONAL_LOGS = "operational_logs"
    OPTIONAL_DOCUMENTS = "optional_documents"


@dataclass(frozen=True)
class DataStoreSpec:
    role: DataStoreRole
    primary_technology: str
    alternatives: Tuple[str, ...]
    workload_description: str
    encryption_in_transit: str
    encryption_at_rest: str
    required_in_production: bool = True
    notes: str = ""


DATA_STORE_ARCHITECTURE: Dict[DataStoreRole, DataStoreSpec] = {
    DataStoreRole.TRANSACTIONAL_STATE: DataStoreSpec(
        role=DataStoreRole.TRANSACTIONAL_STATE,
        primary_technology="postgresql",
        alternatives=(),
        workload_description="Decisions, Bayesian trust, nonces, revoked capabilities, retention & deletion workflows.",
        encryption_in_transit="TLS (sslmode=require|verify-ca|verify-full)",
        encryption_at_rest="KMS-managed volume/tablespace encryption",
        required_in_production=True,
        notes="SQLite is prohibited as the primary production persistence layer. Tenant isolation enforced via RLS.",
    ),
    DataStoreRole.AUDIT_ARTIFACTS: DataStoreSpec(
        role=DataStoreRole.AUDIT_ARTIFACTS,
        primary_technology="object_storage_worm",
        alternatives=("s3_object_lock", "gcs_bucket_lock", "azure_immutable_blob"),
        workload_description="Sealed Merkle batches, external anchors, signed audit snapshots, forensic exports.",
        encryption_in_transit="HTTPS/TLS 1.2+",
        encryption_at_rest="SSE-KMS with customer-managed key",
        required_in_production=True,
        notes="Retention lock mode must be COMPLIANCE or GOVERNANCE; legal holds override deletion.",
    ),
    DataStoreRole.EPHEMERAL_COORDINATION: DataStoreSpec(
        role=DataStoreRole.EPHEMERAL_COORDINATION,
        primary_technology="redis",
        alternatives=(),
        workload_description="Short-lived rate limits, circuit-breaker counters, and distributed locks.",
        encryption_in_transit="TLS (rediss://)",
        encryption_at_rest="Encrypted EBS/managed snapshot if persistence enabled",
        required_in_production=True,
        notes="Not a system of record for durable security or audit state.",
    ),
    DataStoreRole.DURABLE_EVENTS: DataStoreSpec(
        role=DataStoreRole.DURABLE_EVENTS,
        primary_technology="kafka",
        alternatives=("nats", "managed_queue"),
        workload_description="Durable event delivery between gateways, orchestrator, audit, and telemetry.",
        encryption_in_transit="mTLS / TLS",
        encryption_at_rest="Broker disk/topic encryption via KMS",
        required_in_production=True,
        notes="Must support consumer groups, dead-letter queues, and replay.",
    ),
    DataStoreRole.OPERATIONAL_LOGS: DataStoreSpec(
        role=DataStoreRole.OPERATIONAL_LOGS,
        primary_technology="opensearch",
        alternatives=("loki", "managed_siem"),
        workload_description="Structured operational logs, trace correlation, security alerting, and SIEM queries.",
        encryption_in_transit="HTTPS/TLS 1.2+",
        encryption_at_rest="KMS-encrypted indices/chunks",
        required_in_production=True,
        notes="Fed via OpenTelemetry Collector; PII redacted upstream.",
    ),
    DataStoreRole.OPTIONAL_DOCUMENTS: DataStoreSpec(
        role=DataStoreRole.OPTIONAL_DOCUMENTS,
        primary_technology="mongodb",
        alternatives=(),
        workload_description="Optional document store only when a clearly defined document workload justifies it.",
        encryption_in_transit="TLS (tls=true)",
        encryption_at_rest="WiredTiger encryption with KMS",
        required_in_production=False,
        notes="Requires explicit WALMERKLX_MONGODB_WORKLOAD_JUSTIFICATION when enabled in production.",
    ),
}


def _env_bool(env: Mapping[str, str], key: str, default: bool = False) -> bool:
    raw = env.get(key, "").strip().lower()
    if not raw:
        return default
    return raw in _TRUE_VALUES


def validate_tenant_id(tenant_id: str) -> str:
    """Validate a tenant identifier before binding it to a PostgreSQL RLS session variable."""
    value = (tenant_id or "").strip()
    if not _TENANT_ID_RE.match(value):
        raise ValueError(f"Invalid tenant_id for database isolation context: '{tenant_id}'")
    return value


def build_postgres_rls_context_sql(tenant_id: str) -> Tuple[str, Tuple[str]]:
    """Return a parameterized SQL statement to set the transaction-local RLS tenant context.

    Use inside a transaction (`BEGIN ... COMMIT`):
        cur.execute(*build_postgres_rls_context_sql(tenant_id))
    """
    safe_tenant = validate_tenant_id(tenant_id)
    return ("SELECT set_config('app.current_tenant_id', %s, true);", (safe_tenant,))


def validate_production_data_config(env: Optional[Mapping[str, str]] = None) -> List[str]:
    """Validate production data-plane configuration and return a list of violations.

    Empty list means the configuration satisfies all production data requirements.
    """
    cfg = os.environ if env is None else env
    errors: List[str] = []

    # 1. PostgreSQL for transactional state (SQLite forbidden in production)
    db_url = cfg.get("WALMERKLX_DATABASE_URL", cfg.get("DATABASE_URL", "")).strip()
    if not db_url:
        errors.append("WALMERKLX_DATABASE_URL (PostgreSQL) must be set in production.")
    else:
        parsed_db = urlparse(db_url)
        scheme = (parsed_db.scheme or "").lower()
        if scheme.startswith("sqlite") or db_url.lower().endswith((".db", ".sqlite", ".sqlite3")):
            errors.append("SQLite cannot be used as the primary production persistence layer; use PostgreSQL.")
        elif scheme not in ("postgresql", "postgres"):
            errors.append(f"Unsupported production database scheme '{scheme}'; expected postgresql://.")
        else:
            qs = parse_qs(parsed_db.query)
            sslmode = (qs.get("sslmode", [""])[0] or cfg.get("WALMERKLX_DATABASE_SSLMODE", "")).strip().lower()
            if sslmode not in _VALID_PG_SSLMODES:
                errors.append(
                    "PostgreSQL connection must enforce TLS encryption in transit "
                    "(sslmode=require, verify-ca, or verify-full)."
                )

    # 2. Object storage with retention lock for audit artifacts
    obj_endpoint = cfg.get("WALMERKLX_AUDIT_OBJECT_STORE_URL", "").strip()
    if not obj_endpoint:
        errors.append("WALMERKLX_AUDIT_OBJECT_STORE_URL must be set for immutable audit artifacts.")
    elif not obj_endpoint.lower().startswith("https://"):
        errors.append("WALMERKLX_AUDIT_OBJECT_STORE_URL must use https:// (encryption in transit).")

    worm_mode = cfg.get("WALMERKLX_AUDIT_OBJECT_LOCK_MODE", "").strip().upper()
    if worm_mode not in _VALID_WORM_MODES:
        errors.append("WALMERKLX_AUDIT_OBJECT_LOCK_MODE must be COMPLIANCE or GOVERNANCE in production.")

    # 3. Redis (TLS) for short-lived rate limits and distributed locks
    redis_url = cfg.get("WALMERKLX_REDIS_URL", cfg.get("REDIS_URL", "")).strip()
    if not redis_url:
        errors.append("WALMERKLX_REDIS_URL must be set in production for rate limits and distributed locks.")
    else:
        parsed_redis = urlparse(redis_url)
        if parsed_redis.scheme.lower() != "rediss":
            errors.append("WALMERKLX_REDIS_URL must use rediss:// (TLS encryption in transit).")
        if (parsed_redis.hostname or "").lower() in _LOCAL_INFRA_HOSTS:
            errors.append(f"WALMERKLX_REDIS_URL cannot point to a local dev host in production: {parsed_redis.hostname}")

    # 4. Durable event delivery (Kafka, Redpanda, NATS, or managed queue over TLS/mTLS)
    event_bus_url = cfg.get("WALMERKLX_EVENT_BUS_URL", "").strip()
    if not event_bus_url:
        errors.append("WALMERKLX_EVENT_BUS_URL (Kafka, NATS, or managed queue) must be set in production.")
    else:
        parsed_bus = urlparse(event_bus_url)
        bus_scheme = (parsed_bus.scheme or "").lower()
        if bus_scheme not in _VALID_EVENT_BUS_SCHEMES:
            errors.append(
                f"WALMERKLX_EVENT_BUS_URL scheme '{bus_scheme}' is not an approved encrypted/durable transport."
            )
        if (parsed_bus.hostname or "").lower() in _LOCAL_INFRA_HOSTS:
            errors.append(f"WALMERKLX_EVENT_BUS_URL cannot point to a local dev host in production: {parsed_bus.hostname}")

    # 5. Operational logs (OpenSearch, Loki, or managed SIEM)
    log_sink_url = cfg.get("WALMERKLX_LOG_SINK_URL", "").strip()
    if not log_sink_url:
        errors.append("WALMERKLX_LOG_SINK_URL (OpenSearch, Loki, or managed SIEM) must be set in production.")
    elif not log_sink_url.lower().startswith("https://"):
        errors.append("WALMERKLX_LOG_SINK_URL must use https:// (encryption in transit).")

    # 6. Encryption at rest, backup encryption, and PITR
    if not _env_bool(cfg, "WALMERKLX_DB_ENCRYPTION_AT_REST") and not _env_bool(cfg, "WALMERKLX_DATABASE_ENCRYPTION_AT_REST"):
        errors.append("WALMERKLX_DB_ENCRYPTION_AT_REST must be enabled in production.")
    if not _env_bool(cfg, "WALMERKLX_BACKUP_ENCRYPTION_ENABLED") and not _env_bool(cfg, "WALMERKLX_BACKUP_ENCRYPTION"):
        errors.append("WALMERKLX_BACKUP_ENCRYPTION_ENABLED must be enabled in production.")
    if not _env_bool(cfg, "WALMERKLX_PITR_ENABLED"):
        errors.append("WALMERKLX_PITR_ENABLED (point-in-time recovery) must be enabled in production.")

    # 7. Tenant isolation at the DB layer
    if not _env_bool(cfg, "WALMERKLX_DB_RLS_ENABLED") and not _env_bool(cfg, "WALMERKLX_DATABASE_RLS_ENABLED"):
        errors.append("WALMERKLX_DB_RLS_ENABLED (PostgreSQL Row-Level Security) must be enabled in production.")

    # 8. Optional MongoDB requires explicit workload justification
    mongo_uri = cfg.get("MONGODB_URI", cfg.get("MONGO_URI", "")).strip()
    prov_backend = cfg.get("WALMERKLX_PROVENANCE_BACKEND", cfg.get("PROVENANCE_BACKEND", "")).strip().lower()
    if mongo_uri or prov_backend == "mongodb":
        justification = cfg.get("WALMERKLX_MONGODB_WORKLOAD_JUSTIFICATION", "").strip()
        if not justification:
            errors.append(
                "MongoDB is optional in production and requires WALMERKLX_MONGODB_WORKLOAD_JUSTIFICATION "
                "documenting the specific document workload."
            )
        if mongo_uri and "tls=true" not in mongo_uri.lower() and not mongo_uri.lower().startswith("mongodb+srv://"):
            errors.append("MONGODB_URI must enforce TLS (mongodb+srv:// or tls=true) in production.")

    return errors


def validate_data_plane_config(env_name: str, env: Optional[Mapping[str, str]] = None) -> List[str]:
    """Validate Redis / event-bus transport security for development vs staging/production."""
    cfg = os.environ if env is None else env
    mode = (env_name or "development").strip().lower()
    if mode in ("prod", "production"):
        return validate_production_data_config(cfg)

    errors: List[str] = []
    redis_url = cfg.get("WALMERKLX_REDIS_URL", cfg.get("REDIS_URL", "")).strip()
    event_bus_url = cfg.get("WALMERKLX_EVENT_BUS_URL", "").strip()

    if mode in ("stage", "staging"):
        if not redis_url:
            errors.append("WALMERKLX_REDIS_URL must be set in staging.")
        elif urlparse(redis_url).scheme.lower() != "rediss":
            errors.append("WALMERKLX_REDIS_URL must use rediss:// (TLS) in staging.")
        if not event_bus_url:
            errors.append("WALMERKLX_EVENT_BUS_URL must be set in staging.")
        elif urlparse(event_bus_url).scheme.lower() not in _VALID_EVENT_BUS_SCHEMES:
            errors.append(
                f"WALMERKLX_EVENT_BUS_URL scheme '{urlparse(event_bus_url).scheme}' is not allowed in staging (TLS required)."
            )
    else:
        # Development allows local Docker URLs (redis://redis:6379, redpanda://redpanda:9092, etc.)
        if redis_url and urlparse(redis_url).scheme.lower() not in ("redis", "rediss"):
            errors.append(f"Unsupported development WALMERKLX_REDIS_URL scheme: '{urlparse(redis_url).scheme}'")
        if event_bus_url and urlparse(event_bus_url).scheme.lower() not in _DEV_EVENT_BUS_SCHEMES:
            errors.append(f"Unsupported development WALMERKLX_EVENT_BUS_URL scheme: '{urlparse(event_bus_url).scheme}'")

    return errors


# ---------------------------------------------------------------------------
# Schema migrations registry & checksum verification
# ---------------------------------------------------------------------------
def default_migrations_dir() -> str:
    return os.path.normpath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "migrations")
    )


@dataclass(frozen=True)
class MigrationFile:
    version: str
    filename: str
    path: str
    checksum_sha256: str


def list_migrations(migrations_dir: Optional[str] = None) -> List[MigrationFile]:
    """Discover ordered SQL migrations and compute deterministic SHA-256 checksums."""
    target = migrations_dir or default_migrations_dir()
    if not os.path.isdir(target):
        return []
    files = sorted(f for f in os.listdir(target) if f.endswith(".sql"))
    migrations: List[MigrationFile] = []
    for name in files:
        path = os.path.join(target, name)
        with open(path, "rb") as fh:
            digest = hashlib.sha256(fh.read()).hexdigest()
        version = name.split("_", 1)[0]
        migrations.append(MigrationFile(version=version, filename=name, path=path, checksum_sha256=digest))
    return migrations


# ---------------------------------------------------------------------------
# Data retention & deletion workflow state machine
# ---------------------------------------------------------------------------
class DeletionStatus(str, Enum):
    REQUESTED = "REQUESTED"
    APPROVED = "APPROVED"
    EXECUTING = "EXECUTING"
    COMPLETED = "COMPLETED"
    BLOCKED_LEGAL_HOLD = "BLOCKED_LEGAL_HOLD"
    REJECTED = "REJECTED"


@dataclass
class DeletionWorkflow:
    request_id: str
    tenant_id: str
    subject_ref: str
    scope: str  # transactional_pii | agent_state | tenant_offboard
    requested_by: str
    reason: str
    status: DeletionStatus = DeletionStatus.REQUESTED
    approved_by: Optional[str] = None
    crypto_shred_key_id: Optional[str] = None
    completed_at: Optional[str] = None
    audit_trail: List[str] = field(default_factory=list)

    def evaluate_and_execute(
        self,
        *,
        approver: str,
        active_legal_hold: bool,
        worm_locked: bool,
        crypto_shred_key_id: Optional[str] = None,
    ) -> DeletionStatus:
        """Advance a deletion request while honoring legal holds and WORM retention locks."""
        validate_tenant_id(self.tenant_id)
        if active_legal_hold:
            self.status = DeletionStatus.BLOCKED_LEGAL_HOLD
            self.audit_trail.append("blocked: active legal hold prevents deletion")
            return self.status
        if self.scope == "audit_artifacts" or worm_locked:
            self.status = DeletionStatus.BLOCKED_LEGAL_HOLD
            self.audit_trail.append("blocked: WORM retention lock prevents deletion of audit artifacts")
            return self.status
        if not approver or approver == self.requested_by:
            self.status = DeletionStatus.REJECTED
            self.audit_trail.append("rejected: dual-control approval requires a distinct approver")
            return self.status

        self.approved_by = approver
        self.status = DeletionStatus.APPROVED
        self.audit_trail.append(f"approved by {approver}")
        self.status = DeletionStatus.EXECUTING
        if crypto_shred_key_id:
            self.crypto_shred_key_id = crypto_shred_key_id
            self.audit_trail.append(f"crypto-shredded key {crypto_shred_key_id}")
        self.status = DeletionStatus.COMPLETED
        self.completed_at = datetime.now(timezone.utc).isoformat()
        self.audit_trail.append("completed")
        return self.status


# ---------------------------------------------------------------------------
# Restore testing & disaster recovery drill evaluation
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class BackupRestoreRecord:
    test_id: str
    backup_id: str
    encryption_verified: bool
    integrity_check_passed: bool
    rls_isolation_verified: bool
    measured_rpo_seconds: int
    measured_rto_seconds: int

    def meets_objectives(self, *, max_rpo_seconds: int, max_rto_seconds: int) -> bool:
        return (
            self.encryption_verified
            and self.integrity_check_passed
            and self.rls_isolation_verified
            and self.measured_rpo_seconds <= max_rpo_seconds
            and self.measured_rto_seconds <= max_rto_seconds
        )


@dataclass(frozen=True)
class DrDrillRecord:
    drill_id: str
    scenario: str
    target_rpo_seconds: int
    target_rto_seconds: int
    actual_rpo_seconds: int
    actual_rto_seconds: int

    @property
    def passed(self) -> bool:
        return (
            self.actual_rpo_seconds <= self.target_rpo_seconds
            and self.actual_rto_seconds <= self.target_rto_seconds
        )
