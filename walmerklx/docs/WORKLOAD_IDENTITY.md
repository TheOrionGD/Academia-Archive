# Walmerklx Workload Identity (SPIFFE / SPIRE, X.509-SVID, JWT-SVID & KMS/HSM)

## Trust Domains (Strictly Isolated)

| Environment | Trust Domain | SPIRE Config | Default X.509 TTL | Default JWT-SVID TTL |
| :--- | :--- | :--- | :---: | :---: |
| Development | `dev.walmerklx.internal` | `deploy/spire/dev-server.conf` | `1h` | `5m` |
| Staging | `staging.walmerklx.internal` | `deploy/spire/staging-server.conf` | `30m` | `5m` |
| Production | `prod.walmerklx.internal` | `deploy/spire/prod-server.conf` | `15m` | `5m` |

Production **rejects** `dev.walmerklx.internal` and `staging.walmerklx.internal` identities.

## Key Security Guarantees
- **X.509-SVIDs for mTLS:** Managed via `walmerklx-identity/mesh/spiffe_cert_manager.py` with automatic update-stream rotation.
- **JWT-SVIDs for signed claims:** Managed via `walmerklx_platform/common/workload_identity.py` (`JwtSvidManager`), enforcing signature, trust domain, audience, expiry (`exp <= 900s` in production), not-before (`nbf`), and live revocation checks.
- **Automatic rotation:** `SvidRotationManager` rotates credentials at `75%` of TTL with callbacks — zero process restarts.
- **No long-lived private keys in containers:** `assert_no_container_private_keys()` fails closed in production if `.key`, `_key.pem`, `private.pem`, `.p12`, or `.pfx` files are present inside container secret paths.
- **Cloud KMS / HSM signing:** `WALMERKLX_KMS_PROVIDER` (`aws-kms`, `gcp-kms`, `azure-keyvault`, `pkcs11-hsm`) + `WALMERKLX_KMS_KEY_ID` are required in production. `EphemeralDevSigner` is blocked in production.

## Canonical 11-Field Request Context

Every request across Walmerklx carries these fields via `WorkloadRequestContext`:

| Field | HTTP Header | Description |
| :--- | :--- | :--- |
| `trace_id` | `X-Trace-ID` | Distributed trace correlation ID |
| `request_id` | `X-Request-ID` | Per-request unique ID |
| `tenant_id` | `X-Tenant-ID` | Server-verified tenant identifier |
| `source_workload_id` | `X-Source-Workload-ID` | Calling workload SPIFFE ID |
| `destination_workload_id` | `X-Destination-Workload-ID` | Target workload SPIFFE ID |
| `agent_id` | `X-Agent-ID` | Agent SPIFFE ID / identifier |
| `user_id` | `X-User-ID` | Operator / end-user identity (when applicable) |
| `capability_id` | `X-Capability-ID` | Active capability token ID |
| `policy_decision_id` | `X-Policy-Decision-ID` | Authoritative `walmerklx-policy` decision ID |
| `parent_task_id` | `X-Parent-Task-ID` | Causal parent task identifier |
| `risk_classification` | `X-Risk-Classification` | `LOW \| MEDIUM \| HIGH \| CRITICAL` |
