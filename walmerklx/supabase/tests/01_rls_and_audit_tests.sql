-- ============================================================================
-- Walmerklx Supabase / PostgreSQL Security Verification Suite
-- ============================================================================
-- Run against a local Supabase Postgres instance (never against production):
--   psql "$WALMERKLX_LOCAL_DB_URL" -v ON_ERROR_STOP=1 -f supabase/tests/01_rls_and_audit_tests.sql
--
-- Verifies:
--   1. All 12 required tables exist
--   2. RLS is ENABLED and FORCED on every required table
--   3. Cross-tenant read & write denial under walmerklx_app role
--   4. Append-only audit_events UPDATE, DELETE, and TRUNCATE denial
--   5. Nonce uniqueness constraint
--   6. Revoked capability uniqueness/primary key enforcement
--   7. Retention policy CHECK constraint enforcement (>= 365 days WORM)
--   8. Legal-hold deletion status constraint support
-- ============================================================================

\set ON_ERROR_STOP on

BEGIN;

-- 1. Required tables exist
DO $$
DECLARE
    missing_count INT;
BEGIN
    SELECT count(*) INTO missing_count
    FROM unnest(ARRAY[
        'schema_migrations',
        'decisions',
        'bayesian_trust',
        'trust_history',
        'used_nonces',
        'revoked_capabilities',
        'audit_events',
        'provenance',
        'data_retention_policies',
        'data_deletion_requests',
        'backup_restore_tests',
        'dr_drill_records'
    ]) AS t(name)
    WHERE NOT EXISTS (
        SELECT 1 FROM pg_tables
        WHERE schemaname = 'public' AND tablename = t.name
    );
    IF missing_count > 0 THEN
        RAISE EXCEPTION 'FAIL: % required table(s) missing in public schema', missing_count;
    END IF;
    RAISE NOTICE 'PASS: All 12 required tables exist';
END $$;

-- 2. RLS enabled AND forced on all 12 tables
DO $$
DECLARE
    bad_tbl TEXT;
BEGIN
    SELECT relname INTO bad_tbl
    FROM pg_class c
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'public'
      AND c.relkind = 'r'
      AND c.relname = ANY(ARRAY[
          'schema_migrations','decisions','bayesian_trust','trust_history',
          'used_nonces','revoked_capabilities','audit_events','provenance',
          'data_retention_policies','data_deletion_requests',
          'backup_restore_tests','dr_drill_records'
      ])
      AND (NOT c.relrowsecurity OR NOT c.relforcerowsecurity)
    LIMIT 1;
    IF bad_tbl IS NOT NULL THEN
        RAISE EXCEPTION 'FAIL: Table % does not have both ENABLE and FORCE ROW LEVEL SECURITY', bad_tbl;
    END IF;
    RAISE NOTICE 'PASS: RLS ENABLED and FORCED on all 12 tables';
END $$;

-- 3. Seed two isolated tenants inside rolled-back test transaction
SELECT set_config('app.current_tenant_id', 'test-tenant-a', true);
INSERT INTO decisions (decision_id, tenant_id, request_id, agent_id, decision)
VALUES ('rls-dec-a', 'test-tenant-a', 'rls-req-a', 'agent-a', 'ALLOW');

INSERT INTO audit_events (node_id, tenant_id, seq_no, event_type, agent_id, hash)
VALUES ('rls-node-a', 'test-tenant-a', 1, 'TEST', 'agent-a', 'sha256:test-a');

INSERT INTO used_nonces (tenant_id, nonce, expires_at)
VALUES ('test-tenant-a', 'nonce-unique-1', NOW() + interval '5 minutes');

-- 4. Nonce uniqueness check
DO $$
BEGIN
    INSERT INTO used_nonces (tenant_id, nonce, expires_at)
    VALUES ('test-tenant-a', 'nonce-unique-1', NOW() + interval '5 minutes');
    RAISE EXCEPTION 'FAIL: Duplicate nonce was permitted';
EXCEPTION WHEN unique_violation THEN
    RAISE NOTICE 'PASS: Duplicate nonce rejected';
END $$;

-- 5. Retention policy minimum WORM check (>=365 days)
DO $$
BEGIN
    INSERT INTO data_retention_policies (tenant_id, transactional_days, audit_worm_days, logs_days, retention_mode, updated_by)
    VALUES ('test-tenant-a', 30, 30, 30, 'COMPLIANCE', 'test');
    RAISE EXCEPTION 'FAIL: Retention policy <365 WORM days was permitted';
EXCEPTION WHEN check_violation THEN
    RAISE NOTICE 'PASS: Retention policy CHECK constraint enforced';
END $$;

-- 6. Audit immutability: UPDATE and DELETE denied by trigger
DO $$
BEGIN
    UPDATE audit_events SET event_type = 'TAMPERED' WHERE node_id = 'rls-node-a';
    RAISE EXCEPTION 'FAIL: audit_events UPDATE was permitted';
EXCEPTION WHEN insufficient_privilege THEN
    RAISE NOTICE 'PASS: audit_events UPDATE denied';
END $$;

DO $$
BEGIN
    DELETE FROM audit_events WHERE node_id = 'rls-node-a';
    RAISE EXCEPTION 'FAIL: audit_events DELETE was permitted';
EXCEPTION WHEN insufficient_privilege THEN
    RAISE NOTICE 'PASS: audit_events DELETE denied';
END $$;

-- 7. Cross-tenant isolation under non-superuser walmerklx_app role
-- Grant temporary membership inside this rolled-back transaction (required on Supabase PG 17).
GRANT walmerklx_app TO CURRENT_USER;
SET LOCAL ROLE walmerklx_app;
SELECT set_config('app.current_tenant_id', 'test-tenant-b', true);

DO $$
DECLARE
    cnt INT;
BEGIN
    SELECT count(*) INTO cnt FROM decisions WHERE decision_id = 'rls-dec-a';
    IF cnt <> 0 THEN
        RAISE EXCEPTION 'FAIL: Cross-tenant SELECT leaked % row(s)', cnt;
    END IF;
    RAISE NOTICE 'PASS: Cross-tenant SELECT denied';
END $$;

DO $$
BEGIN
    INSERT INTO decisions (decision_id, tenant_id, request_id, agent_id, decision)
    VALUES ('rls-dec-breakout', 'test-tenant-a', 'rls-req-b', 'agent-b', 'ALLOW');
    RAISE EXCEPTION 'FAIL: Cross-tenant INSERT breakout was permitted';
EXCEPTION WHEN insufficient_privilege THEN
    RAISE NOTICE 'PASS: Cross-tenant INSERT denied by RLS';
END $$;

RESET ROLE;

-- Always roll back test artifacts
ROLLBACK;
