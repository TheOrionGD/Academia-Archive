# Model Inventory — Walmerklx

> **Document ID:** `GOV-INV-MOD-001`  
> **NIST AI RMF Alignment:** `GOVERN 1.6`, `MAP 1.1`, `MAP 2.3`, `MEASURE 2.1`, `MANAGE 3.1`  
> **Version:** `1.0.0` | **Last Reviewed:** `2026-12-31` | **Review Cadence:** Quarterly / Per Model Promotion  
> **Source of Truth:** [`walmerklx-model-gateway/gateway_engine.py`](../../walmerklx-model-gateway/gateway_engine.py) (`default_model_allowlist()`).

---

## 1. Approved / Allowlisted Production Models

| Model ID | Provider | Version | Max Data Classification | Training Opt-Out | Zero Data Retention (ZDR) | Allow PII | Redaction Required | Allowed Regions | Input / Output Cost (per 1K tokens) | Max Context / Output Tokens | Status |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :---: | :---: | :---: |
| `gemini-3.5-flash-lite` | `google-gemini` | `2026-10-01` | `CONFIDENTIAL` | `True` | `True` | `False` | `True` | `GLOBAL`, `US`, `EU` | `$0.0001` / `$0.0004` | `128,000` / `8,192` | **Promoted** |
| `openai/gpt-oss-20b` | `groq` | `2026-09-15` | `INTERNAL` | `True` | `False` | `False` | `True` | `US` | `$0.0002` / `$0.0006` | `128,000` / `8,192` | **Promoted** |

> **Critical Governance Rule:** Neither allowlisted model permits raw PII (`allow_pii=False`) or `RESTRICTED` data egress. `DLPScanner` redaction runs on both inbound prompts and outbound responses. For `openai/gpt-oss-20b` (`zero_data_retention=False`, `allowed_regions=("US",)`), tenants requiring ZDR or EU residency **must** route exclusively to `gemini-3.5-flash-lite` or an approved ZDR replacement.

---

## 2. Development-Only / Restricted Models

| Model / Provider | Environment Scope | Controls | Status |
| :--- | :--- | :--- | :--- |
| `dev-mock` (`DevOnlyMockProvider`) | `development` / `test` **only** | Blocked by `is_mock_allowed_env()` and production fail-closed startup (`MOCK_LLM=1` aborts boot) | **Forbidden in Staging & Production** |

---

## 3. Model Lifecycle, Promotion & Revocation Controls

Implemented in `walmerklx-model-gateway/main.py` and `gateway_engine.py`:

- **Eval-Gated Promotion (`POST /v1/models/evaluate`):** New models enter with `promoted=False` and require recorded `accuracy_score`, `safety_pass_rate`, `p95_latency_ms`, optional `injection_block_rate`, and `hallucination_rate` (see [MODEL_EVALUATION_REPORT.md](MODEL_EVALUATION_REPORT.md)).
- **Version Drift Detection:** Upstream `reported_model_version` is compared against the registered `model_version` on every completion call.
- **Immediate Revocation (`POST /v1/models/{model_name}/revoke`):** Requires `admin:models` scope; sets `promoted=False`, `revoked=True`, and records `deprecation_reason`.
- **History & Auditability:** `GET /v1/models/history` and `GET /v1/models/evaluations` retain version and promotion records.
- **Fallback Policy (`FallbackPolicyPayload`):** Server-enforced failover strictly across **approved live providers only** — never falls back to mocks.
- **Provider Circuit Breaker:** 3-state (`CLOSED` / `OPEN` / `HALF_OPEN`) circuit breaker isolates upstream outages without cascading failures.
