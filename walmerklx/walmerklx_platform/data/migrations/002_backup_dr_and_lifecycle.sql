-- ============================================================================
-- Migration 002: Retention Controls, Deletion Workflows, Restore & DR Tracking
-- ============================================================================

CREATE TABLE IF NOT EXISTS data_retention_policies (
    tenant_id           TEXT PRIMARY KEY,
    transactional_days  INTEGER NOT NULL CHECK (transactional_days >= 1),
    audit_worm_days     INTEGER NOT NULL CHECK (audit_worm_days >= 365),
    logs_days           INTEGER NOT NULL CHECK (logs_days >= 30),
    retention_mode      TEXT NOT NULL CHECK (retention_mode IN ('COMPLIANCE', 'GOVERNANCE')),
    updated_by          TEXT NOT NULL,
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE data_retention_policies ENABLE ROW LEVEL SECURITY;
ALTER TABLE data_retention_policies FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_data_retention_policies ON data_retention_policies;
CREATE POLICY tenant_isolation_data_retention_policies ON data_retention_policies
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''))
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''));

CREATE TABLE IF NOT EXISTS data_deletion_requests (
    request_id          TEXT PRIMARY KEY,
    tenant_id           TEXT NOT NULL,
    subject_ref         TEXT NOT NULL,
    scope               TEXT NOT NULL CHECK (scope IN ('transactional_pii', 'agent_state', 'tenant_offboard')),
    status              TEXT NOT NULL CHECK (status IN ('REQUESTED', 'APPROVED', 'EXECUTING', 'COMPLETED', 'BLOCKED_LEGAL_HOLD', 'REJECTED')),
    requested_by        TEXT NOT NULL,
    approved_by         TEXT,
    crypto_shred_key_id TEXT,
    reason              TEXT NOT NULL,
    requested_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at        TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_deletion_requests_tenant_status ON data_deletion_requests (tenant_id, status);

ALTER TABLE data_deletion_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE data_deletion_requests FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_data_deletion_requests ON data_deletion_requests;
CREATE POLICY tenant_isolation_data_deletion_requests ON data_deletion_requests
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''))
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''));

CREATE TABLE IF NOT EXISTS backup_restore_tests (
    test_id                 TEXT PRIMARY KEY,
    backup_id               TEXT NOT NULL,
    target_env              TEXT NOT NULL,
    encryption_verified     BOOLEAN NOT NULL,
    pitr_target_timestamp   TIMESTAMPTZ NOT NULL,
    measured_rpo_seconds    INTEGER NOT NULL CHECK (measured_rpo_seconds >= 0),
    measured_rto_seconds    INTEGER NOT NULL CHECK (measured_rto_seconds >= 0),
    integrity_check_passed  BOOLEAN NOT NULL,
    rls_isolation_verified  BOOLEAN NOT NULL,
    executed_by             TEXT NOT NULL,
    executed_at             TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    notes                   TEXT
);

CREATE TABLE IF NOT EXISTS dr_drill_records (
    drill_id                TEXT PRIMARY KEY,
    scenario                TEXT NOT NULL,
    region_primary          TEXT NOT NULL,
    region_failover         TEXT NOT NULL,
    target_rpo_seconds      INTEGER NOT NULL CHECK (target_rpo_seconds > 0),
    target_rto_seconds      INTEGER NOT NULL CHECK (target_rto_seconds > 0),
    actual_rpo_seconds      INTEGER NOT NULL CHECK (actual_rpo_seconds >= 0),
    actual_rto_seconds      INTEGER NOT NULL CHECK (actual_rto_seconds >= 0),
    passed                  BOOLEAN NOT NULL,
    executed_by             TEXT NOT NULL,
    executed_at             TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    findings_summary        TEXT
);
