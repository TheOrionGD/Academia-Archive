-- ============================================================================
-- Migration 003: Hardened Row-Level Security & Least-Privilege Roles
-- ============================================================================
-- Enforces fail-closed tenant isolation on every tenant-owned table and
-- removes default PUBLIC / Data API write access.
--
-- Tenant context MUST be derived from authenticated server-side context and
-- bound per transaction via:
--   SELECT set_config('app.current_tenant_id', '<tenant-id>', true);
-- ============================================================================

-- 1. Revoke wildcard PUBLIC/Data API privileges on all core tables
DO $$
DECLARE
    tbl TEXT;
BEGIN
    FOREACH tbl IN ARRAY ARRAY[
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
    ]
    LOOP
        EXECUTE format('REVOKE ALL ON TABLE public.%I FROM PUBLIC;', tbl);
        IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'anon') THEN
            EXECUTE format('REVOKE ALL ON TABLE public.%I FROM anon;', tbl);
        END IF;
        IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'authenticated') THEN
            EXECUTE format('REVOKE ALL ON TABLE public.%I FROM authenticated;', tbl);
        END IF;
    END LOOP;
END $$;

-- 2. Defense-in-depth: ensure RLS is ENABLED and FORCED on operational tables too
ALTER TABLE backup_restore_tests ENABLE ROW LEVEL SECURITY;
ALTER TABLE backup_restore_tests FORCE ROW LEVEL SECURITY;

ALTER TABLE dr_drill_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE dr_drill_records FORCE ROW LEVEL SECURITY;

ALTER TABLE schema_migrations ENABLE ROW LEVEL SECURITY;
ALTER TABLE schema_migrations FORCE ROW LEVEL SECURITY;

-- 3. Create least-privilege application roles (idempotent, NOLOGIN by default;
--    bind login credentials externally via secret manager, never in migrations).
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'walmerklx_app') THEN
        CREATE ROLE walmerklx_app NOLOGIN NOINHERIT;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'walmerklx_audit_writer') THEN
        CREATE ROLE walmerklx_audit_writer NOLOGIN NOINHERIT;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'walmerklx_audit_reader') THEN
        CREATE ROLE walmerklx_audit_reader NOLOGIN NOINHERIT;
    END IF;
END $$;

GRANT USAGE ON SCHEMA public TO walmerklx_app, walmerklx_audit_writer, walmerklx_audit_reader;

-- Standard application role: tenant-scoped CRUD on operational tables (no audit mutation)
GRANT SELECT, INSERT, UPDATE, DELETE ON
    decisions,
    bayesian_trust,
    trust_history,
    used_nonces,
    revoked_capabilities,
    provenance,
    data_retention_policies,
    data_deletion_requests
TO walmerklx_app;

GRANT USAGE, SELECT ON SEQUENCE trust_history_id_seq TO walmerklx_app;

-- Separate audit writer (append-only) and audit reader (read-only) roles
GRANT INSERT, SELECT ON audit_events TO walmerklx_audit_writer;
REVOKE UPDATE, DELETE, TRUNCATE ON audit_events FROM walmerklx_audit_writer, walmerklx_app, walmerklx_audit_reader;

GRANT SELECT ON audit_events TO walmerklx_audit_reader;
GRANT SELECT ON audit_events TO walmerklx_app;
