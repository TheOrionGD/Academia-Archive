# Database Schema — Walmerklx

> Source references: [TECH_STACK.md](TECH_STACK.md), [ARCHITECTURE.md](ARCHITECTURE.md), `Mesh/src/security/`, `Mesh/src/audit/`, `Mesh/src/siem/`, `Mesh/src/mesh/`.

## 1. Database technologies

Walmerklx uses direct SQLite connections through Python standard-library `sqlite3`. Optional MongoDB provenance is implemented through PyMongo/MongoDB.

No Prisma schema, SQL migration framework or repository-provided seed SQL was found.

## 2. SQLite decision store

Default path: `walmerklx_system/walmerklx_decisions.db` according to source path construction.

### `decisions`

| Column | SQLite type | Requirement | Purpose |
|---|---|---|---|
| `decision_id` | TEXT | Primary key | Decision identifier |
| `request_id` | TEXT | Required | Correlated request |
| `agent_id` | TEXT | Required | DID or agent identifier |
| `resource` | TEXT | Optional | Protected resource |
| `action` | TEXT | Optional | Requested action |
| `decision` | TEXT | Required | Allow/deny decision |
| `soar_action` | TEXT | Optional | SOAR response |
| `reason` | TEXT | Optional | Explanation |
| `risk_level` | TEXT | Optional | Risk classification |
| `risk_score` | REAL | Optional | Numeric risk |
| `opa_allow` | INTEGER | Optional | Policy boolean |
| `identity_valid` | INTEGER | Optional | Identity boolean |
| `cap_valid` | INTEGER | Optional | Capability boolean |
| `trust_mean` | REAL | Optional | Bayesian mean |
| `entropy` | REAL | Optional | Payload entropy |
| `drift` | REAL | Optional | Semantic drift |
| `full_json` | TEXT | Optional | Full decision JSON |
| `timestamp` | REAL | Required | Epoch timestamp |

Indexes are configured by `scripts/upgrade_decisions_db.py` for agent, request, decision, timestamp and risk fields.

### `bayesian_trust`

| Column | SQLite type | Requirement |
|---|---|---|
| `agent_id` | TEXT | Primary key |
| `alpha` | REAL | Required |
| `beta` | REAL | Required |

### `trust_history`

| Column | SQLite type | Requirement |
|---|---|---|
| `id` | INTEGER | Primary key, autoincrement |
| `agent_id` | TEXT | Required |
| `timestamp` | REAL | Required |
| `is_positive` | INTEGER | Required |
| `weight` | INTEGER | Required |
| `event_id` | TEXT | Optional |

### `used_nonces`

| Column | SQLite type | Requirement |
|---|---|---|
| `nonce` | TEXT | Primary key |
| `expires_at` | REAL | Required epoch expiry |

### `revoked_capabilities`

| Column | SQLite type | Requirement |
|---|---|---|
| `signature_hex` | TEXT | Primary key |
| `revoked_at` | REAL | Required epoch timestamp |

## 3. Audit DAG store

Default module path: `audit_dag.db`; the desktop/API code also checks `walmerklx_audit.db` in known locations.

### `audit_events`

| Column | SQLite type | Requirement |
|---|---|---|
| `node_id` | TEXT | Primary key |
| `request_id` | TEXT | Optional |
| `timestamp` | REAL | Optional |
| `event_type` | TEXT | Optional |
| `agent_id` | TEXT | Optional |
| `source` | TEXT | Optional |
| `destination` | TEXT | Optional |
| `parent_nodes` | TEXT | JSON list |
| `event_data` | TEXT | JSON |
| `hash` | TEXT | SHA3-256 node hash |

Parent nodes are stored as JSON text. Hashing follows the implementation's canonical JSON plus XORed parent hash description.

## 4. Provenance store

Default SQLite path: `walmerklx_provenance.db`.

### `provenance`

| Column | SQLite type | Requirement |
|---|---|---|
| `prov_id` | TEXT | Primary key |
| `parent_prov_ids` | TEXT | JSON list, required |
| `source` | TEXT | Required |
| `origin` | TEXT | Required |
| `agent` | TEXT | Required |
| `timestamp` | REAL | Required |
| `data_hash` | TEXT | Required |
| `taint_state` | TEXT | Required |
| `integrity` | TEXT | Required |
| `secrecy` | TEXT | Required |

## 5. MongoDB provenance

The optional MongoDB provenance adapter uses a collection and creates indexes on:

- `prov_id`, unique
- `agent`
- `timestamp`
- `parent_prov_ids`
- compound `agent` and `timestamp`

MongoDB is selected through `PROVENANCE_BACKEND=mongodb` or `WALMERKLX_PROVENANCE_BACKEND=mongodb`; URI and database values are environment-dependent.

## 6. Relationships

- `decisions.agent_id` conceptually references a DID/workload, but no foreign-key relationship is declared.
- `trust_history.agent_id` references a Bayesian trust agent identifier.
- `audit_events.parent_nodes` is a JSON representation of parent node IDs.
- `provenance.parent_prov_ids` is a JSON representation of parent provenance IDs.
- Capability signature revocation is stored independently by signature hash.

## 7. Example records

```text
bayesian_trust(agent_id='did:walmerklx:test-agent', alpha=3.0, beta=2.0)
audit_events(node_id='evt_example', request_id='req_example', event_type='POLICY_DECISION',
             agent_id='did:walmerklx:test-agent', parent_nodes='[]', hash='<64 hex characters>')
provenance(prov_id='prov_example', agent='did:walmerklx:test-agent',
           taint_state='CLEAN', integrity='MEDIUM', secrecy='CONFIDENTIAL')
```

These are documentation examples, not runtime seed data.

## 8. Integrity, migrations and lifecycle

- SQLite concurrency utilities configure busy timeout and WAL mode.
- Tables are initialized with `CREATE TABLE IF NOT EXISTS`.
- `scripts/upgrade_decisions_db.py` provides decisions-store index migration/upgrades.
- No seed command or general migration runner was verified.
- SQLite is local persistence, not distributed consensus.
- MongoDB indexes are created when the adapter initializes.

## 9. Cross-references

- [Architecture](ARCHITECTURE.md)
- [API reference](API_DOCUMENTATION.md)
- [Environment template](.env.example)
