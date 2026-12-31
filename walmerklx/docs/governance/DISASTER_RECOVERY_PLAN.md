# Disaster Recovery Plan (DRP) — Walmerklx

> **Document ID:** `GOV-DRP-001`  
> **NIST AI RMF Alignment:** `MANAGE 2.4`, `MANAGE 4.2`  
> **Version:** `1.0.0` | **Effective Date:** `2026-12-31` | **Review Cadence:** Annual / Per DR Drill  
> **Technical Source:** [`docs/PRODUCTION_DATA_ARCHITECTURE.md`](../PRODUCTION_DATA_ARCHITECTURE.md), [`config/slos.yaml`](../../config/slos.yaml), `walmerklx_platform/data/migrations/002_backup_dr_and_lifecycle.sql`.

---

## 1. Recovery Objectives (Authoritative SLOs)

| Objective | Metric (`config/slos.yaml`) | Target | Window |
| :--- | :--- | :---: | :--- |
| **Recovery Point Objective (RPO)** | `recovery.rpo.seconds` | **`< 300 seconds` (5 minutes)** | `continuous` |
| **Recovery Time Objective (RTO)** | `recovery.rto.seconds` | **`< 1800 seconds` (30 minutes)** | `per_incident` |
| **Audit Integrity** | `audit.privileged_actions.coverage_ratio` | **`100%`** (verified via Merkle root / WORM) | `30d` |

---

## 2. Backup & Durability Architecture

| Datastore | Backup Mechanism | Encryption | Isolation / Immutability |
| :--- | :--- | :--- | :--- |
| **PostgreSQL** (transactional state, trust, nonces, revocations) | Continuous WAL archiving + automated base backups (`WALMERKLX_PITR_ENABLED=true`) | KMS key **distinct** from app signing keys (`WALMERKLX_BACKUP_ENCRYPTION_ENABLED=true`) | Cross-AZ / cross-region encrypted storage |
| **WORM Object Storage** (Merkle batches, external anchors, snapshots) | S3 Object Lock / GCS Bucket Lock / Azure Immutable Blob (`COMPLIANCE` or `GOVERNANCE`) | SSE-KMS (customer-managed key) | Immutable retention lock; write-once |
| **Redis** (ephemeral rate limits & locks) | Rebuilt on boot (ephemeral); optional encrypted snapshots | `rediss://` + KMS if persisted | No permanent security state depends solely on Redis |
| **Kafka / NATS** (durable event delivery) | Broker topic replication & replay | mTLS + KMS broker disks | Multi-node cluster |
| **OpenSearch / Loki / SIEM** | Snapshot/index retention per `logs_days` | HTTPS + KMS | Separate operational sink |

---

## 3. Step-by-Step Recovery Procedure

1. **Declare Disaster & Activate Command:** Open SEV-1 incident per [INCIDENT_RESPONSE_PLAN.md](INCIDENT_RESPONSE_PLAN.md); freeze non-essential deployments.
2. **Verify Infrastructure & Trust Plane:** Bring up target region Kubernetes cluster (`deploy/k8s/`), default-deny `NetworkPolicy`, SPIRE servers (`deploy/spire/prod-server.conf`), and Cloud KMS access.
3. **Restore PostgreSQL (PITR):**
   - Restore latest encrypted base backup + replay WAL segments to target recovery timestamp (within `5 min` RPO).
   - Verify applied migrations checksums in `schema_migrations`.
   - **Mandatory RLS Gate:** Verify `ENABLE/FORCE ROW LEVEL SECURITY` policies on all tenant-scoped tables and test zero cross-tenant leakage.
4. **Verify WORM Audit Continuity:** Confirm accessibility of WORM object storage buckets and validate latest sealed Merkle batch roots against restored `audit_events`.
5. **Restore Event Bus & Redis:** Start Kafka/NATS (replay unacknowledged events where safe; preserve idempotency keys) and clean Redis instances.
6. **Restore Services in Dependency Order:**
   1. `walmerklx-audit` (`:8106`) & `walmerklx-identity` (`:8101`)
   2. `walmerklx-policy` (`:8102`) & `walmerklx-telemetry` (`:8107`)
   3. `walmerklx-tool-gateway` (`:8104`), `walmerklx-model-gateway` (`:8105`), `walmerklx-admin-api` (`:8108`)
   4. `walmerklx-agent-orchestrator` (`:8103`)
   5. `walmerklx-gateway` (`:8100`) — verify `/health` and `/ready` on all services before opening ingress.
7. **Post-Recovery Validation:** Confirm zero unauthenticated tool calls, verify W3C trace propagation, reconcile revocation list (`RevocationRegistry`), and record achieved RPO/RTO.

---

## 4. Restore Testing & DR Drills

- **Scheduled Restore Tests:** Restore an encrypted PostgreSQL backup into an isolated environment, validate integrity and **RLS tenant isolation**, and record results in the `backup_restore_tests` table.
- **Periodic Failover Drills:** Test regional failover, event-bus replay, WORM accessibility, and PITR recovery against `< 5m` RPO and `< 30m` RTO; record outcomes in `dr_drill_records` (`DrDrillRecord.passed`).
- **Current Status:** Schema, validation code, and SLO definitions are **implemented in source**; **first live production DR drill is required prior to production ATO** (tracked as `RSK-14` in [RISK_REGISTER.md](RISK_REGISTER.md)).
