# Walmerklx Supabase PostgreSQL Setup Guide

## Responsibility Split

Supabase provides managed PostgreSQL hosting, TLS connections, and Row-Level Security (RLS) capabilities. The project owner remains responsible for verifying **plan-specific** features before staging or production use:

- Point-in-Time Recovery (PITR) and automated backup retention windows
- Encryption at rest / KMS options
- Compliance certifications and BAA/DPA requirements
- Separate Supabase projects for **staging** and **production** (never reuse databases across environments)
- Least-privilege app role credentials, TLS `sslmode=verify-full`, and secret rotation

## 1. Local Development (Docker Desktop)

```powershell
npx supabase --version
npx supabase start
npx supabase status
psql "<local-db-url-from-status>" -v ON_ERROR_STOP=1 -f supabase/tests/01_rls_and_audit_tests.sql
npx supabase stop
```

## 2. Hosted Project Linking (Requires User's Own Org & Project)

Do **not** invent a project ref or password:

```powershell
npx supabase login
npx supabase link --project-ref YOUR_PROJECT_REF
npx supabase db push --dry-run
```

Only run `npx supabase db push` after verifying:
1. Target project ref matches the intended environment (staging vs production).
2. Migration dry-run shows no destructive `DROP`/`TRUNCATE` operations.
3. Backups are confirmed before applying schema changes.

## 3. Environment Variables

Configure via your secret manager or untracked `.env` (never commit real connection strings):

```env
WALMERKLX_PROVENANCE_BACKEND=postgresql
WALMERKLX_DATABASE_URL=postgresql://walmerklx_app:<PASSWORD>@db.<PROJECT_REF>.supabase.co:5432/postgres?sslmode=verify-full
WALMERKLX_DATABASE_SSLMODE=verify-full
WALMERKLX_DATABASE_RLS_ENABLED=true
WALMERKLX_DATABASE_ENCRYPTION_AT_REST=true
WALMERKLX_BACKUP_ENCRYPTION=true
WALMERKLX_PITR_ENABLED=true
```

## 4. Tenant Isolation & Audit Immutability

- Every tenant-owned table enforces both `ENABLE ROW LEVEL SECURITY` and `FORCE ROW LEVEL SECURITY`.
- Services MUST set transaction-local tenant context derived from authenticated server-side identity:
  ```sql
  SELECT set_config('app.current_tenant_id', '<tenant-id>', true);
  ```
- `audit_events` blocks `UPDATE`, `DELETE`, and `TRUNCATE` via triggers and role grants.
- Rollback note: PostgreSQL DDL migrations in this repository are additive/idempotent; if a rollback is required, restore from a verified PITR/backup snapshot rather than running ad-hoc destructive SQL against `audit_events`.
