-- ============================================================================
-- Walmerklx — DEVELOPMENT-ONLY Seed Data
-- ============================================================================
-- NEVER run against staging or production databases.
-- Contains only harmless synthetic development records (no secrets, no real
-- users, no API keys, no private keys, no personal data).
-- ============================================================================

BEGIN;

-- Bind transaction-local tenant context for RLS compliance
SELECT set_config('app.current_tenant_id', 'dev-tenant-alpha', true);

-- 1. Development retention policy (low-risk local testing)
INSERT INTO data_retention_policies (
    tenant_id, transactional_days, audit_worm_days, logs_days, retention_mode, updated_by
)
VALUES (
    'dev-tenant-alpha', 30, 365, 30, 'GOVERNANCE', 'dev-seed'
)
ON CONFLICT (tenant_id) DO NOTHING;

-- 2. Single harmless test agent with neutral Bayesian prior (alpha=1, beta=1)
INSERT INTO bayesian_trust (tenant_id, agent_id, alpha, beta)
VALUES ('dev-tenant-alpha', 'dev-test-agent', 1.0, 1.0)
ON CONFLICT (tenant_id, agent_id) DO NOTHING;

-- 3. Minimal low-risk policy decision record for a low-risk test tool
INSERT INTO decisions (
    decision_id, tenant_id, request_id, agent_id, resource, action,
    decision, reason, risk_level, risk_score, opa_allow, identity_valid, cap_valid, trust_mean
)
VALUES (
    'dev-dec-001',
    'dev-tenant-alpha',
    'dev-req-001',
    'dev-test-agent',
    'tool:local_echo',
    'read',
    'ALLOW',
    'Seeded low-risk development policy decision',
    'LOW',
    0.05,
    true,
    true,
    true,
    0.5
)
ON CONFLICT (decision_id) DO NOTHING;

COMMIT;
