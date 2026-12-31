-- ============================================================================
-- Migration 004: Append-Only Audit Ledger Immutability Controls
-- ============================================================================
-- Reinforces append-only guarantees on `audit_events` against UPDATE, DELETE,
-- and TRUNCATE operations. Compatible with Merkle batching and verify_audit.py.
-- ============================================================================

CREATE OR REPLACE FUNCTION prevent_audit_events_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
SECURITY INVOKER
SET search_path = public
AS $$
BEGIN
    RAISE EXCEPTION 'audit_events is append-only; % operations are forbidden', TG_OP
        USING ERRCODE = '42501';
END;
$$;

-- Row-level UPDATE / DELETE guard (idempotent)
DROP TRIGGER IF EXISTS trg_audit_events_no_update ON audit_events;
CREATE TRIGGER trg_audit_events_no_update
    BEFORE UPDATE OR DELETE ON audit_events
    FOR EACH ROW EXECUTE FUNCTION prevent_audit_events_mutation();

-- Statement-level TRUNCATE guard
DROP TRIGGER IF EXISTS trg_audit_events_no_truncate ON audit_events;
CREATE TRIGGER trg_audit_events_no_truncate
    BEFORE TRUNCATE ON audit_events
    FOR EACH STATEMENT EXECUTE FUNCTION prevent_audit_events_mutation();

-- Lock down sequence/function execute permissions from PUBLIC
REVOKE ALL ON FUNCTION prevent_audit_events_mutation() FROM PUBLIC;
