-- ============================================================================
-- Migration 001: Initial Production PostgreSQL Schema & Tenant RLS Isolation
-- ============================================================================
-- Replaces local SQLite persistence for production transactional state.
-- Every tenant-scoped table enforces PostgreSQL Row-Level Security (RLS)
-- bound to the transaction-local setting `app.current_tenant_id`.
--
-- Fail-closed behavior: if `app.current_tenant_id` is unset or empty,
-- policies evaluate to FALSE and zero rows are visible or writable.
-- ============================================================================

CREATE TABLE IF NOT EXISTS schema_migrations (
    version         TEXT PRIMARY KEY,
    checksum_sha256 TEXT NOT NULL,
    applied_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    applied_by      TEXT NOT NULL DEFAULT CURRENT_USER
);

-- ----------------------------------------------------------------------------
-- Policy & Authorization Decisions
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS decisions (
    decision_id     TEXT PRIMARY KEY,
    tenant_id       TEXT NOT NULL,
    request_id      TEXT NOT NULL,
    agent_id        TEXT NOT NULL,
    resource        TEXT,
    action          TEXT,
    decision        TEXT NOT NULL,
    soar_action     TEXT,
    reason          TEXT,
    risk_level      TEXT,
    risk_score      DOUBLE PRECISION,
    opa_allow       BOOLEAN,
    identity_valid  BOOLEAN,
    cap_valid       BOOLEAN,
    trust_mean      DOUBLE PRECISION,
    entropy         DOUBLE PRECISION,
    drift           DOUBLE PRECISION,
    full_json       JSONB,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_decisions_tenant_created ON decisions (tenant_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_decisions_tenant_agent   ON decisions (tenant_id, agent_id);
CREATE INDEX IF NOT EXISTS idx_decisions_tenant_request ON decisions (tenant_id, request_id);
CREATE INDEX IF NOT EXISTS idx_decisions_tenant_risk    ON decisions (tenant_id, risk_level);

ALTER TABLE decisions ENABLE ROW LEVEL SECURITY;
ALTER TABLE decisions FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_decisions ON decisions;
CREATE POLICY tenant_isolation_decisions ON decisions
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''))
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''));

-- ----------------------------------------------------------------------------
-- Bayesian Trust State & History
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS bayesian_trust (
    tenant_id       TEXT NOT NULL,
    agent_id        TEXT NOT NULL,
    alpha           DOUBLE PRECISION NOT NULL CHECK (alpha > 0),
    beta            DOUBLE PRECISION NOT NULL CHECK (beta > 0),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (tenant_id, agent_id)
);

ALTER TABLE bayesian_trust ENABLE ROW LEVEL SECURITY;
ALTER TABLE bayesian_trust FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_bayesian_trust ON bayesian_trust;
CREATE POLICY tenant_isolation_bayesian_trust ON bayesian_trust
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''))
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''));

CREATE TABLE IF NOT EXISTS trust_history (
    id              BIGSERIAL PRIMARY KEY,
    tenant_id       TEXT NOT NULL,
    agent_id        TEXT NOT NULL,
    recorded_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    is_positive     BOOLEAN NOT NULL,
    weight          INTEGER NOT NULL DEFAULT 1,
    event_id        TEXT,
    FOREIGN KEY (tenant_id, agent_id) REFERENCES bayesian_trust (tenant_id, agent_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_trust_history_tenant_agent ON trust_history (tenant_id, agent_id, recorded_at DESC);

ALTER TABLE trust_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE trust_history FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_trust_history ON trust_history;
CREATE POLICY tenant_isolation_trust_history ON trust_history
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''))
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''));

-- ----------------------------------------------------------------------------
-- Replay Protection Nonces & Capability Revocations
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS used_nonces (
    tenant_id       TEXT NOT NULL,
    nonce           TEXT NOT NULL,
    expires_at      TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (tenant_id, nonce)
);

CREATE INDEX IF NOT EXISTS idx_used_nonces_expires ON used_nonces (expires_at);

ALTER TABLE used_nonces ENABLE ROW LEVEL SECURITY;
ALTER TABLE used_nonces FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_used_nonces ON used_nonces;
CREATE POLICY tenant_isolation_used_nonces ON used_nonces
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''))
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''));

CREATE TABLE IF NOT EXISTS revoked_capabilities (
    tenant_id       TEXT NOT NULL,
    signature_hex   TEXT NOT NULL,
    revoked_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    reason          TEXT,
    PRIMARY KEY (tenant_id, signature_hex)
);

ALTER TABLE revoked_capabilities ENABLE ROW LEVEL SECURITY;
ALTER TABLE revoked_capabilities FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_revoked_capabilities ON revoked_capabilities;
CREATE POLICY tenant_isolation_revoked_capabilities ON revoked_capabilities
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''))
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''));

-- ----------------------------------------------------------------------------
-- Append-Only Audit Events Index (Payloads & Artifacts Anchored in WORM Object Storage)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS audit_events (
    node_id         TEXT PRIMARY KEY,
    tenant_id       TEXT NOT NULL,
    seq_no          BIGINT NOT NULL,
    request_id      TEXT,
    occurred_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    event_type      TEXT NOT NULL,
    agent_id        TEXT NOT NULL,
    source          TEXT,
    destination     TEXT,
    parent_nodes    JSONB NOT NULL DEFAULT '[]'::jsonb,
    event_data      JSONB NOT NULL DEFAULT '{}'::jsonb,
    artifact_uri    TEXT,
    hash            TEXT NOT NULL,
    UNIQUE (tenant_id, seq_no)
);

CREATE INDEX IF NOT EXISTS idx_audit_events_tenant_seq ON audit_events (tenant_id, seq_no);
CREATE INDEX IF NOT EXISTS idx_audit_events_tenant_req ON audit_events (tenant_id, request_id);

ALTER TABLE audit_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_events FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_audit_events ON audit_events;
CREATE POLICY tenant_isolation_audit_events ON audit_events
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''))
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''));

CREATE OR REPLACE FUNCTION prevent_audit_events_mutation()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'audit_events is append-only; % operations are forbidden', TG_OP;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_audit_events_no_update ON audit_events;
CREATE TRIGGER trg_audit_events_no_update
    BEFORE UPDATE OR DELETE ON audit_events
    FOR EACH ROW EXECUTE FUNCTION prevent_audit_events_mutation();

-- ----------------------------------------------------------------------------
-- Causal Provenance Ledger
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS provenance (
    prov_id         TEXT PRIMARY KEY,
    tenant_id       TEXT NOT NULL,
    parent_prov_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
    source          TEXT NOT NULL,
    origin          TEXT NOT NULL,
    agent           TEXT NOT NULL,
    occurred_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    data_hash       TEXT NOT NULL,
    taint_state     TEXT NOT NULL,
    integrity       TEXT NOT NULL,
    secrecy         TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_provenance_tenant_agent_time ON provenance (tenant_id, agent, occurred_at DESC);

ALTER TABLE provenance ENABLE ROW LEVEL SECURITY;
ALTER TABLE provenance FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_provenance ON provenance;
CREATE POLICY tenant_isolation_provenance ON provenance
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''))
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), ''));
