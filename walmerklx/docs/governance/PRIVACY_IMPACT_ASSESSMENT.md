# Privacy Impact Assessment (PIA) — Walmerklx

> **Document ID:** `GOV-PIA-001`  
> **NIST AI RMF Alignment:** `MAP 1.2`, `MAP 3.5`, `MEASURE 2.10`, `MANAGE 2.2`  
> **Regulatory Reference:** GDPR, CCPA/CPRA, HIPAA (if `medical_agent` processes ePHI), EU AI Act  
> **Version:** `1.0.0` | **Last Reviewed:** `2026-12-31` | **Review Cadence:** Annual / On Schema or Vendor Change

---

## 1. Processing Overview & Purposes

| Attribute | Details |
| :--- | :--- |
| **System** | Walmerklx Zero-Trust Multi-Agent Security Platform |
| **Processing Purpose** | Zero-trust policy enforcement, multi-agent workflow orchestration, LLM inference mediation, security auditing, and telemetry |
| **Data Subjects** | Platform operators, tenant end-users, and domain-specific subjects (patients in `medical_agent`, clients in `finance_agent`/`legal_agent`, students in `trifecta_agent`, customers in `ecommerce_agent`) |
| **Categories of Personal Data** | Operator identifiers (`user_id`, `sub`), email/phone, financial identifiers (credit cards, account refs), medical identifiers (MRN/EHR), free-text prompts |
| **Sensitive / Special Category Data** | Health/PHI (`medical_agent`), financial/AML (`finance_agent`), legal privilege (`legal_agent`), minors' education data (`trifecta_agent` — if used by minors) |

---

## 2. Third-Party Processors (Sub-Processors)

| Processor | Purpose | Training Opt-Out | Zero Data Retention (ZDR) | Allowed Regions | Data Ceiling |
| :--- | :--- | :---: | :---: | :--- | :---: |
| **Google Gemini (`google-gemini`)** | LLM inference (`gemini-3.5-flash-lite`) | `True` | `True` | `GLOBAL`, `US`, `EU` | `CONFIDENTIAL` (`allow_pii=False`) |
| **Groq (`groq`)** | LLM inference (`openai/gpt-oss-20b`) | `True` | **`False`** | **`US` only** | `INTERNAL` (`allow_pii=False`) |
| **Cloud Infrastructure / DB / KMS** | Hosting, PostgreSQL, WORM storage, KMS/HSM | N/A | N/A | Deployment-configured | `RESTRICTED` |

> **Operational Requirement:** Executed Data Processing Agreements (DPAs), Standard Contractual Clauses (SCCs) for cross-border transfers, and a HIPAA BAA (if `medical_agent` handles live ePHI) **must** be signed before processing production personal data.

---

## 3. Privacy Risk Analysis & Technical Mitigations

| Privacy Risk | Mitigation (Source-Implemented) | Residual Risk / Action |
| :--- | :--- | :--- |
| **Unintended PII/PHI egress to LLM** | `DLPScanner` (17 rules, Luhn credit card validation, MRN/SSN/email/phone redaction) on prompt & response; `allow_pii=False` on all allowlisted models | **Low–Med** — Regex DLP may miss unstructured indirect identifiers; enforce de-identification at ingestion |
| **Raw prompts or secrets stored in operational logs** | `StructuredJsonFormatter` auto-redacts secret keys and raw prompt keys (`prompt`, `raw_prompt`, `system_prompt`, `messages`, `input_text`, `completion`) | **Low** |
| **Cross-tenant personal data disclosure** | `enforce_tenant_boundary()` + PostgreSQL `FORCE ROW LEVEL SECURITY` (`app.current_tenant_id`) | **Low** — Verify live RLS in staging/prod |
| **Data retention beyond lawful basis / inability to delete** | `data_retention_policies` (`transactional_days`, `audit_worm_days`, `logs_days`); `DeletionWorkflow` with legal-hold check, dual control (`approver != requested_by`), and **crypto-shredding** (`crypto_shred_key_id`) | **Low–Med** — Balance GDPR erasure rights against immutable WORM audit retention (use crypto-shredding for subject identifiers) |
| **Groq non-ZDR / US residency mismatch** | Model spec explicitly marks `zero_data_retention=False` and `allowed_regions=("US",)`; gateway blocks requests specifying `EU` residency | **Low** — Route EU/ZDR tenants exclusively to ZDR-compliant models |
| **Model training on customer data** | `training_opt_out=True` enforced on both allowlisted models | **Low** — Verify contractually with providers |

---

## 4. Data Subject Rights Support

- **Access / Portability:** Tenant-scoped queries via `walmerklx-audit` and transactional PostgreSQL tables.
- **Erasure ("Right to be Forgotten"):** Executed via `data_deletion_requests` (`DeletionWorkflow`), with automatic check for active legal holds and WORM audit locks; crypto-shredding renders encrypted subject payloads unrecoverable without breaking Merkle hash integrity.
- **Automated Decision-Making Safeguards (GDPR Art. 22):** High-stakes swarms (`medical_agent`, `legal_agent`, `finance_agent`, `smart_city_agent`) are technically constrained to `RECOMMENDATION` or `HUMAN_APPROVED_EXECUTION` autonomy levels with mandatory human approval nodes.

---

## 5. Sign-Off Checklist (Required Pre-Production)

- [ ] Executed DPAs with Google Cloud / Gemini and Groq (if enabled).
- [ ] HIPAA BAA executed (if `medical_agent` processes real ePHI).
- [ ] Tenant-specific `data_retention_policies` configured and verified.
- [ ] Privacy Notice updated to disclose AI-assisted processing and human oversight.
- [ ] DPO approval recorded.
