-- ============================================================================
-- Migration 005: Additional Performance Indexes & Integrity Constraints
-- ============================================================================
-- All statements are idempotent and non-destructive.
-- ============================================================================

-- Ensure non-empty tenant identifiers on core tables
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'chk_decisions_tenant_nonempty') THEN
        ALTER TABLE decisions ADD CONSTRAINT chk_decisions_tenant_nonempty CHECK (length(trim(tenant_id)) > 0);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'chk_audit_events_tenant_nonempty') THEN
        ALTER TABLE audit_events ADD CONSTRAINT chk_audit_events_tenant_nonempty CHECK (length(trim(tenant_id)) > 0);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'chk_audit_events_hash_nonempty') THEN
        ALTER TABLE audit_events ADD CONSTRAINT chk_audit_events_hash_nonempty CHECK (length(trim(hash)) > 0);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'chk_audit_events_seq_nonneg') THEN
        ALTER TABLE audit_events ADD CONSTRAINT chk_audit_events_seq_nonneg CHECK (seq_no >= 0);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'chk_provenance_tenant_nonempty') THEN
        ALTER TABLE provenance ADD CONSTRAINT chk_provenance_tenant_nonempty CHECK (length(trim(tenant_id)) > 0);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'chk_used_nonces_tenant_nonempty') THEN
        ALTER TABLE used_nonces ADD CONSTRAINT chk_used_nonces_tenant_nonempty CHECK (length(trim(tenant_id)) > 0);
    END IF;
END $$;

-- Helpful query indexes for multi-tenant observability and forensics
CREATE INDEX IF NOT EXISTS idx_audit_events_tenant_occurred ON audit_events (tenant_id, occurred_at DESC);
CREATE INDEX IF NOT EXISTS idx_audit_events_tenant_type     ON audit_events (tenant_id, event_type);
CREATE INDEX IF NOT EXISTS idx_revoked_caps_tenant_time     ON revoked_capabilities (tenant_id, revoked_at DESC);
CREATE INDEX IF NOT EXISTS idx_provenance_tenant_taint      ON provenance (tenant_id, taint_state);
CREATE INDEX IF NOT EXISTS idx_deletion_req_tenant_time     ON data_deletion_requests (tenant_id, requested_at DESC);
