# Walmerklx Supabase PostgreSQL Project

This directory contains the Supabase local configuration (`config.jsonc`), PostgreSQL migrations, dev-only seed data, and RLS/audit verification tests for Walmerklx.

## Structure

- `config.jsonc` — Supabase CLI v3 local project configuration (never overwrite blindly)
- `migrations/`
  - `00000000000000_extensions.sql` — `pgcrypto` and `uuid-ossp` in `extensions` schema
  - `001_initial_schema.sql` — Core tables and base RLS policies (synced from `walmerklx_platform/data/migrations/`)
  - `002_backup_dr_and_lifecycle.sql` — Retention, deletion workflow, backup restore, and DR drill tables
  - `003_security_rls.sql` — Least-privilege roles (`walmerklx_app`, `walmerklx_audit_writer`, `walmerklx_audit_reader`), forced RLS, and revoked `PUBLIC`/Data API access
  - `004_audit_immutability.sql` — `BEFORE UPDATE/DELETE/TRUNCATE` triggers on `audit_events`
  - `005_indexes_and_constraints.sql` — Idempotent constraints and multi-tenant query indexes
- `seed.sql` — **Development-only** synthetic seed data (never run against staging/production)
- `tests/01_rls_and_audit_tests.sql` — SQL security verification suite (rolled back automatically)
- `functions/` — Reserved for Edge Functions
- `types/` — Reserved for generated TypeScript types

## Common Local Commands

```powershell
npx supabase --version
npx supabase start
npx supabase status
npx supabase db reset            # LOCAL DEV ONLY — never run on staging/production
npx supabase db diff
npx supabase gen types typescript --local
npx supabase stop
```

## Hosted Linking & Safe Migration Push

```powershell
npx supabase login
npx supabase link --project-ref YOUR_PROJECT_REF
npx supabase db push --dry-run   # Review migration plan first!
# Only after confirming target project and zero destructive changes:
npx supabase db push
```

See [docs/SUPABASE_SETUP.md](../docs/SUPABASE_SETUP.md) for full setup, security boundaries, and backup/PITR notes.
