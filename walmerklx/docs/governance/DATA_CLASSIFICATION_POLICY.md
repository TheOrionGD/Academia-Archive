# Data Classification Policy — Walmerklx

> **Document ID:** `GOV-POL-DC-001`  
> **NIST AI RMF Alignment:** `GOVERN 1.2`, `MAP 1.2`, `MAP 3.5`, `MANAGE 2.2`  
> **Version:** `1.0.0` | **Effective Date:** `2026-12-31` | **Review Cadence:** Semi-Annual  
> **Enforcement Sources:** `walmerklx-policy/opaf/authorization_engine.py`, `walmerklx-policy/policies/tool_registry.json`, `walmerklx-model-gateway/gateway_engine.py`, `walmerklx-model-gateway/security/dlp.py`, `walmerklx_platform/common/observability.py`.

---

## 1. Classification Lattice (Ordinal Ranking)

Walmerklx enforces a strict 4-tier ordinal classification lattice in both authorization policy (`CLASSIFICATION_LEVELS`) and model egress gating (`CLASSIFICATION_RANK`):

| Rank | Label | Definition & Examples | Storage & Transport | External LLM Egress Allowed? | Default Retention (Config) |
| :-: | :--- | :--- | :--- | :--- | :--- |
| `1` | **`PUBLIC`** | Intentionally public documentation, public market feeds, non-sensitive educational content | Standard integrity controls; TLS in transit | Yes — both allowlisted models | Per tenant policy |
| `2` | **`INTERNAL`** | Internal operational configs, non-secret source code, SBOMs, sanitized telemetry, inventory data | TLS in transit; KMS at rest; tenant-isolated | Yes — `gemini-3.5-flash-lite` or `openai/gpt-oss-20b` (DLP-redacted) | Per `data_retention_policies.transactional_days` |
| `3` | **`CONFIDENTIAL`** | Customer contracts, financial analysis drafts, proprietary playbooks, non-public risk models | TLS in transit; KMS at rest; RLS enforced; strict RBAC | **Only** `gemini-3.5-flash-lite` (ZDR=True, DLP-redacted). **Blocked** on `openai/gpt-oss-20b` | Per tenant policy + WORM for audit |
| `4` | **`RESTRICTED`** | Raw credentials, API keys, private keys, SSNs, credit cards, PHI/MRNs, unredacted EHR, grid/emergency control secrets, legal filings | TLS/mTLS + separate KMS key; RLS + dual control; WORM audit | **Strictly prohibited** to current external allowlisted models (`max_data_classification <= CONFIDENTIAL`) | WORM compliance/governance lock; crypto-shredding for subject PII |

---

## 2. Mandatory Handling Rules

1. **Fail-Closed Ceiling Check:** A capability, tool (`max_secrecy_clearance`), or model (`max_data_classification`) **cannot** process data ranked higher than its maximum allowed classification. Requests violating this ceiling fail closed (`403`).
2. **DLP Redaction Before Egress & Return:** `walmerklx-model-gateway` executes 17 DLP rules (`OPENAI_KEY`, `ANTHROPIC_KEY`, `AWS_ACCESS_KEY`, `AWS_SECRET_KEY`, `GITHUB_TOKEN`, `GOOGLE_API_KEY`, `PRIVATE_KEY`, `JWT_TOKEN`, `BEARER_TOKEN`, `SLACK_TOKEN`, `STRIPE_KEY`, `SECRET_ASSIGNMENT`, `CREDIT_CARD` [Luhn-validated], `US_SSN`, `MEDICAL_RECORD`, `EMAIL_ADDRESS`, `PHONE_NUMBER`) on **both** inbound prompts and outbound responses.
3. **No Raw Secrets in Audit or Logs:** `sanitize_findings_for_audit()` strips matched secret values before writing audit records. `StructuredJsonFormatter` automatically replaces secret keys and raw prompt keys (`prompt`, `raw_prompt`, `system_prompt`, `messages`, `input_text`, `completion`) with `[REDACTED]`.
4. **Data Residency Enforcement:** Requests specifying `data_residency` are checked against the model's `allowed_regions` (`GLOBAL`/`US`/`EU` for Gemini; `US` only for Groq).
5. **No Long-Lived Keys in Containers:** Private keys (`.key`, `_key.pem`, `private.pem`, `.p12`, `.pfx`) are forbidden inside production container secret paths.
6. **Deletion & Legal Hold:** Subject deletion flows through `data_deletion_requests` (`DeletionWorkflow`), is blocked by active legal holds or WORM-locked audit records, requires dual-control approval (`approver != requested_by`), and supports crypto-shredding via `crypto_shred_key_id`.

---

## 3. Reclassification & Exceptions

- **Default Label:** Unclassified internal payloads default to `INTERNAL` (`CompletionGatewayRequest.data_classification = "INTERNAL"`).
- **Downgrading:** Reclassifying data downward (e.g., `RESTRICTED` → `INTERNAL`) requires documented sanitization/de-identification and DPO / Data Owner approval.
- **No Ad-Hoc Exceptions:** Allowing `RESTRICTED` or raw PII egress to an external LLM requires a formal policy update, signed BAA/DPA + ZDR verification, and CISO + DPO sign-off.
