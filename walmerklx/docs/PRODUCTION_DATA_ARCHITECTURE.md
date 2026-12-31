# Production Data Architecture — Walmerklx

> Generated from [`walmerklx_platform/common/data_architecture.py`](../walmerklx_platform/common/data_architecture.py), [`walmerklx_platform/data/migrations/001_initial_schema.sql`](../walmerklx_platform/data/migrations/001_initial_schema.sql), and [`config/production.env.example`](../config/production.env.example).

## 1. Canonical Datastore Split

SQLite is permitted for local development and automated tests only. In production, `validate_production_data_config()` fails closed unless the following split is configured:

| Role | Primary Technology | Alternatives | Transport Encryption | At-Rest Encryption | Required |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `transactional_state` | `postgresql` | — | TLS (`sslmode=require\|verify-ca\|verify-full`) | KMS-managed volume/tablespace | Yes |
| `audit_artifacts` | `object_storage_worm` | `s3_object_lock`, `gcs_bucket_lock`, `azure_immutable_blob` | HTTPS / TLS 1.2+ | SSE-KMS (customer-managed key) | Yes |
| `ephemeral_coordination` | `redis` | — | TLS (`rediss://`) | Encrypted volume/snapshot | Yes |
| `durable_events` | `kafka` | `nats`, `managed_queue` | mTLS / TLS | Broker disk/topic KMS encryption | Yes |
| `operational_logs` | `opensearch` | `loki`, `managed_siem` | HTTPS / TLS 1.2+ | KMS-encrypted indices/chunks | Yes |
| `optional_documents` | `mongodb` | — | TLS (`tls=true` or `mongodb+srv://`) | WiredTiger KMS encryption | No |

> Enabling MongoDB in production requires setting `WALMERKLX_MONGODB_WORKLOAD_JUSTIFICATION`.

> **Local-Production Profile Note:** Local production (`scripts/check_release_gates.py --profile local-production`) uses the hash-chained append-only Walmerklx audit ledger (`walmerklx-audit`) instead of cloud object storage. Cloud object storage (`WALMERKLX_AUDIT_OBJECT_STORE_URL`, `WALMERKLX_AUDIT_OBJECT_LOCK_MODE`) remains required only for the `cloud-production` profile (`--strict-production`).

## 2. Production Environment Variables

Required settings in `config/production.env.example`:

- `WALMERKLX_DATABASE_URL` (`postgresql://...?sslmode=verify-full`)
- `WALMERKLX_DB_RLS_ENABLED=true`
- `WALMERKLX_DB_ENCRYPTION_AT_REST=true`
- `WALMERKLX_BACKUP_ENCRYPTION_ENABLED=true`
- `WALMERKLX_PITR_ENABLED=true`
- `WALMERKLX_AUDIT_OBJECT_STORE_URL` (`https://...`)
- `WALMERKLX_AUDIT_OBJECT_LOCK_MODE` (`COMPLIANCE` or `GOVERNANCE`)
- `WALMERKLX_REDIS_URL` (`rediss://...`)
- `WALMERKLX_EVENT_BUS_URL` (`kafka+ssl://...`, `nats+tls://...`, `amqps://...`, `sqs://...`, or `pubsub://...`)
- `WALMERKLX_LOG_SINK_URL` (`https://...`)

## 3. PostgreSQL Schema & Row-Level Security (RLS)

Initial migration [`001_initial_schema.sql`](../walmerklx_platform/data/migrations/001_initial_schema.sql) defines `schema_migrations` plus tenant-isolated tables with RLS enabled and explicit policies:

- `decisions` (`tenant_isolation_decisions`)
- `bayesian_trust` (`tenant_isolation_bayesian_trust`)
- `trust_history` (`tenant_isolation_trust_history`)
- `used_nonces` (`tenant_isolation_used_nonces`)
- `revoked_capabilities` (`tenant_isolation_revoked_capabilities`)
- `audit_events` (`tenant_isolation_audit_events`)
- `provenance` (`tenant_isolation_provenance`)

Session context is set per transaction using `build_postgres_rls_context_sql(tenant_id)` (`SELECT set_config('app.current_tenant_id', %s, true);`). Migration checksums are verified via `list_migrations()`.

## 4. Retention, Deletion & Recovery

- **Deletion workflows (`DeletionWorkflow`):** Enforces dual-control approval (approver must differ from requester), supports crypto-shredding key references, and blocks deletion when an active legal hold or WORM retention lock applies (`BLOCKED_LEGAL_HOLD`).
- **Restore & DR validation:** `BackupRestoreRecord` verifies encryption, integrity, RLS isolation, and RPO/RTO bounds; `DrDrillRecord` validates drill outcomes against targets (`slo-rpo < 300s`, `slo-rto < 1800s` in `config/slos.yaml`).
