"""Verification suite for the Walmerklx production data architecture."""

from __future__ import annotations

import os
import sys

import pytest

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from walmerklx_platform.common.data_architecture import (
    DATA_STORE_ARCHITECTURE,
    BackupRestoreRecord,
    DataStoreRole,
    DeletionStatus,
    DeletionWorkflow,
    DrDrillRecord,
    build_postgres_rls_context_sql,
    list_migrations,
    validate_production_data_config,
)
from walmerklx_platform.common.walmerklx_env import validate_runtime_config


def _valid_prod_env() -> dict[str, str]:
    return {
        "WALMERKLX_DATABASE_URL": "postgresql://walmerklx:secret@pg.prod.internal:5432/walmerklx?sslmode=verify-full",
        "WALMERKLX_DB_RLS_ENABLED": "true",
        "WALMERKLX_DB_ENCRYPTION_AT_REST": "true",
        "WALMERKLX_BACKUP_ENCRYPTION_ENABLED": "true",
        "WALMERKLX_PITR_ENABLED": "true",
        "WALMERKLX_AUDIT_OBJECT_STORE_URL": "https://s3.us-east-1.amazonaws.com/walmerklx-audit-worm",
        "WALMERKLX_AUDIT_OBJECT_LOCK_MODE": "COMPLIANCE",
        "WALMERKLX_REDIS_URL": "rediss://redis.prod.internal:6379/0",
        "WALMERKLX_EVENT_BUS_URL": "kafka+ssl://kafka.prod.internal:9093",
        "WALMERKLX_LOG_SINK_URL": "https://opensearch.prod.internal:9200",
    }


def test_canonical_datastore_split_matches_spec():
    assert set(DATA_STORE_ARCHITECTURE.keys()) == {
        DataStoreRole.TRANSACTIONAL_STATE,
        DataStoreRole.AUDIT_ARTIFACTS,
        DataStoreRole.EPHEMERAL_COORDINATION,
        DataStoreRole.DURABLE_EVENTS,
        DataStoreRole.OPERATIONAL_LOGS,
        DataStoreRole.OPTIONAL_DOCUMENTS,
    }
    assert DATA_STORE_ARCHITECTURE[DataStoreRole.TRANSACTIONAL_STATE].primary_technology == "postgresql"
    assert DATA_STORE_ARCHITECTURE[DataStoreRole.AUDIT_ARTIFACTS].primary_technology == "object_storage_worm"
    assert DATA_STORE_ARCHITECTURE[DataStoreRole.EPHEMERAL_COORDINATION].primary_technology == "redis"
    assert DATA_STORE_ARCHITECTURE[DataStoreRole.DURABLE_EVENTS].primary_technology == "kafka"
    assert "nats" in DATA_STORE_ARCHITECTURE[DataStoreRole.DURABLE_EVENTS].alternatives
    assert DATA_STORE_ARCHITECTURE[DataStoreRole.OPERATIONAL_LOGS].primary_technology == "opensearch"
    assert "loki" in DATA_STORE_ARCHITECTURE[DataStoreRole.OPERATIONAL_LOGS].alternatives
    assert DATA_STORE_ARCHITECTURE[DataStoreRole.OPTIONAL_DOCUMENTS].required_in_production is False


def test_valid_production_data_config_passes():
    assert validate_production_data_config(_valid_prod_env()) == []


def test_sqlite_rejected_in_production():
    env = _valid_prod_env()
    env["WALMERKLX_DATABASE_URL"] = "sqlite:///walmerklx_decisions.db"
    errors = validate_production_data_config(env)
    assert any("SQLite" in e for e in errors)


def test_plaintext_transports_rejected_in_production():
    env = _valid_prod_env()
    env["WALMERKLX_DATABASE_URL"] = "postgresql://walmerklx:secret@pg.prod.internal:5432/walmerklx"
    env["WALMERKLX_REDIS_URL"] = "redis://redis.prod.internal:6379/0"
    env["WALMERKLX_AUDIT_OBJECT_STORE_URL"] = "http://objectstore.prod.internal:9000/audit"
    env["WALMERKLX_LOG_SINK_URL"] = "http://opensearch.prod.internal:9200"
    env["WALMERKLX_EVENT_BUS_URL"] = "http://kafka.prod.internal:8080"
    errors = validate_production_data_config(env)
    assert len(errors) == 5


def test_encryption_pitr_and_rls_flags_required():
    env = _valid_prod_env()
    env["WALMERKLX_DB_ENCRYPTION_AT_REST"] = "false"
    env["WALMERKLX_BACKUP_ENCRYPTION_ENABLED"] = "false"
    env["WALMERKLX_PITR_ENABLED"] = "false"
    env["WALMERKLX_DB_RLS_ENABLED"] = "false"
    errors = validate_production_data_config(env)
    assert len(errors) == 4


def test_optional_mongodb_requires_justification_and_tls():
    env = _valid_prod_env()
    env["PROVENANCE_BACKEND"] = "mongodb"
    env["MONGODB_URI"] = "mongodb://mongo.prod.internal:27017/walmerklx"
    errors = validate_production_data_config(env)
    assert any("WALMERKLX_MONGODB_WORKLOAD_JUSTIFICATION" in e for e in errors)
    assert any("TLS" in e for e in errors)

    env["WALMERKLX_MONGODB_WORKLOAD_JUSTIFICATION"] = "Unstructured agent trace document archival."
    env["MONGODB_URI"] = "mongodb+srv://mongo.prod.internal/walmerklx"
    assert validate_production_data_config(env) == []


def test_validate_runtime_config_data_plane_hook(monkeypatch):
    monkeypatch.setenv("WALMERKLX_ENV", "production")
    monkeypatch.setenv("WALMERKLX_CORS_ORIGINS", "https://console.example.com")
    monkeypatch.setenv("WALMERKLX_DATABASE_URL", "sqlite:///local.db")
    with pytest.raises(RuntimeError, match="SQLite"):
        validate_runtime_config(service="walmerklx-audit", require_data_plane=True)


def test_postgres_rls_context_sql_is_parameterized():
    sql, params = build_postgres_rls_context_sql("tenant-alpha")
    assert "set_config('app.current_tenant_id', %s, true)" in sql
    assert params == ("tenant-alpha",)
    with pytest.raises(ValueError):
        build_postgres_rls_context_sql("bad tenant; DROP TABLE decisions;--")


def test_migrations_enforce_rls_and_append_only_audit():
    migrations = list_migrations()
    assert len(migrations) >= 2
    assert [m.version for m in migrations[:2]] == ["001", "002"]
    assert all(len(m.checksum_sha256) == 64 for m in migrations)

    with open(migrations[0].path, "r", encoding="utf-8") as fh:
        sql_001 = fh.read()
    for table in ("decisions", "bayesian_trust", "trust_history", "used_nonces", "revoked_capabilities", "audit_events", "provenance"):
        assert f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;" in sql_001
        assert f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY;" in sql_001
    assert "prevent_audit_events_mutation" in sql_001
    assert "current_setting('app.current_tenant_id', true)" in sql_001


def test_deletion_workflow_respects_legal_hold_worm_and_dual_control():
    wf = DeletionWorkflow(
        request_id="del-1",
        tenant_id="tenant-alpha",
        subject_ref="agent-1",
        scope="transactional_pii",
        requested_by="alice",
        reason="GDPR Art. 17 erasure",
    )
    assert wf.evaluate_and_execute(approver="bob", active_legal_hold=True, worm_locked=False) == DeletionStatus.BLOCKED_LEGAL_HOLD
    assert wf.evaluate_and_execute(approver="bob", active_legal_hold=False, worm_locked=True) == DeletionStatus.BLOCKED_LEGAL_HOLD
    assert wf.evaluate_and_execute(approver="alice", active_legal_hold=False, worm_locked=False) == DeletionStatus.REJECTED
    assert (
        wf.evaluate_and_execute(
            approver="bob",
            active_legal_hold=False,
            worm_locked=False,
            crypto_shred_key_id="kms-key-123",
        )
        == DeletionStatus.COMPLETED
    )
    assert wf.crypto_shred_key_id == "kms-key-123"


def test_restore_test_and_dr_drill_objectives():
    restore = BackupRestoreRecord(
        test_id="rt-1",
        backup_id="bk-2026-12-31",
        encryption_verified=True,
        integrity_check_passed=True,
        rls_isolation_verified=True,
        measured_rpo_seconds=120,
        measured_rto_seconds=600,
    )
    assert restore.meets_objectives(max_rpo_seconds=300, max_rto_seconds=900) is True
    assert restore.meets_objectives(max_rpo_seconds=60, max_rto_seconds=900) is False

    drill = DrDrillRecord(
        drill_id="dr-1",
        scenario="primary-region-outage",
        target_rpo_seconds=300,
        target_rto_seconds=1800,
        actual_rpo_seconds=180,
        actual_rto_seconds=1200,
    )
    assert drill.passed is True


def test_doc_and_production_env_template_cover_data_split():
    doc_path = os.path.join(REPO_ROOT, "docs", "PRODUCTION_DATA_ARCHITECTURE.md")
    env_path = os.path.join(REPO_ROOT, "config", "production.env.example")
    assert os.path.exists(doc_path)
    assert os.path.exists(env_path)
    with open(env_path, "r", encoding="utf-8") as fh:
        env_text = fh.read()
    for key in (
        "WALMERKLX_DATABASE_URL",
        "WALMERKLX_DB_RLS_ENABLED",
        "WALMERKLX_DB_ENCRYPTION_AT_REST",
        "WALMERKLX_BACKUP_ENCRYPTION_ENABLED",
        "WALMERKLX_PITR_ENABLED",
        "WALMERKLX_AUDIT_OBJECT_STORE_URL",
        "WALMERKLX_AUDIT_OBJECT_LOCK_MODE",
        "WALMERKLX_REDIS_URL",
        "WALMERKLX_EVENT_BUS_URL",
        "WALMERKLX_LOG_SINK_URL",
    ):
        assert key in env_text
