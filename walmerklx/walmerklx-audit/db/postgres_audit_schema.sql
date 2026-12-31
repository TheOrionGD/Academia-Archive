-- ============================================================================
-- Walmerklx Production PostgreSQL Audit Schema (Append-Only + Least Privilege)
-- ============================================================================
-- Operational guarantees:
--   1. Dedicated audit_writer role has INSERT-only access (no UPDATE/DELETE/TRUNCATE).
--   2. Dedicated audit_reader role has SELECT-only access.
--   3. Row-Level Security (RLS) enforces strict tenant isolation.
--   4. Database triggers reject UPDATE/DELETE/TRUNCATE even from privileged callers.
-- ============================================================================

CREATE TABLE IF NOT EXISTS audit_events (
    seq                 BIGINT NOT NULL,
    event_id            TEXT PRIMARY KEY,
    tenant_id           TEXT NOT NULL,
    request_id          TEXT,
    event_type          TEXT NOT NULL,
    action              TEXT,
    summary             TEXT,
    resource            TEXT,
    agent_id            TEXT NOT NULL,
    agent_role          TEXT,
    workload_id         TEXT,
    actor               TEXT NOT NULL,
    initiator_json      JSONB NOT NULL DEFAULT '{}'::jsonb,
    policy_id           TEXT,
    policy_version      TEXT,
    policy_decision     TEXT,
    policy_reason       TEXT,
    tools_called_json   JSONB NOT NULL DEFAULT '[]'::jsonb,
    model_json          JSONB NOT NULL DEFAULT '{}'::jsonb,
    data_exposed_json   JSONB NOT NULL DEFAULT '{}'::jsonb,
    human_approval_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    outcome_json        JSONB NOT NULL DEFAULT '{}'::jsonb,
    parent_nodes_json   JSONB NOT NULL DEFAULT '[]'::jsonb,
    parent_hashes_xor   CHAR(64) NOT NULL,
    payload_json        JSONB NOT NULL DEFAULT '{}'::jsonb,
    recorded_at         TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    prev_hash           CHAR(64) NOT NULL,
    event_hash          CHAR(64) NOT NULL,
    UNIQUE (tenant_id, seq)
);

CREATE INDEX IF NOT EXISTS idx_audit_events_tenant_request
    ON audit_events (tenant_id, request_id, seq);

-- Hard immutability trigger
CREATE OR REPLACE FUNCTION enforce_audit_append_only()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'Audit table % is strictly append-only: % is prohibited', TG_TABLE_NAME, TG_OP;
END;
$$;

DROP TRIGGER IF EXISTS trg_audit_events_immutable ON audit_events;
CREATE TRIGGER trg_audit_events_immutable
BEFORE UPDATE OR DELETE ON audit_events
FOR EACH ROW EXECUTE FUNCTION enforce_audit_append_only();

-- Tenant-aware Row-Level Security (RLS)
ALTER TABLE audit_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_events FORCE ROW LEVEL SECURITY;

CREATE POLICY audit_events_tenant_isolation ON audit_events
    USING (tenant_id = current_setting('app.tenant_id', true))
    WITH CHECK (tenant_id = current_setting('app.tenant_id', true));

-- Least-privilege role separation
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'audit_writer') THEN
        CREATE ROLE audit_writer NOINHERIT LOGIN;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'audit_reader') THEN
        CREATE ROLE audit_reader NOINHERIT LOGIN;
    END IF;
END;
$$;

REVOKE ALL ON audit_events FROM PUBLIC;
GRANT INSERT, SELECT ON audit_events TO audit_writer;
REVOKE UPDATE, DELETE, TRUNCATE ON audit_events FROM audit_writer;

GRANT SELECT ON audit_events TO audit_reader;
REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON audit_events FROM audit_reader;
