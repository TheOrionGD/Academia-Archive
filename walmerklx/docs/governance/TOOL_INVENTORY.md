# Tool Inventory — Walmerklx

> **Document ID:** `GOV-INV-TOOL-001`  
> **NIST AI RMF Alignment:** `MAP 1.1`, `MAP 2.2`, `MANAGE 2.1–2.3`  
> **Version:** `1.0.0` | **Last Reviewed:** `2026-12-31` | **Review Cadence:** Quarterly  
> **Source of Truth:** [`walmerklx-policy/policies/tool_registry.json`](../../walmerklx-policy/policies/tool_registry.json) and [`walmerklx-tool-gateway/autonomy_control.py`](../../walmerklx-tool-gateway/autonomy_control.py).

---

## 1. Hardened Autonomy Tool Contracts (`walmerklx-tool-gateway`)

These 11 tools have explicit typed input/output schemas, resource/timeout/memory/cost limits, dry-run support, idempotency requirements (for mutations), and compensating rollback actions.

| Tool Name | Category | Mutation? | Risk Level | Timeout / Memory / Max Cost | Network Allowed? | Dual Control Required? | Compensating Action |
| :--- | :--- | :---: | :---: | :--- | :---: | :---: | :--- |
| `read_document` | `read` | No | `LOW` | `2000 ms` / `64 MB` / `$0.10` | No (`sandbox/docs/` only) | No | — |
| `fetch_public_api` | `read` | No | `LOW` | `3000 ms` / `64 MB` / `$0.20` | Yes (`api.example.com`) | No | — |
| `update_ticket` | `operations` | Yes | `MEDIUM` | `3000 ms` / `32 MB` / `$1.00` | No | No | `revert_ticket_status` |
| `transfer_funds` | `money_movement` | Yes | `CRITICAL` | `5000 ms` / `128 MB` / `$50.00` | No | **Yes** | `reverse_transfer` |
| `delete_data` | `data_deletion` | Yes | `CRITICAL` | `5000 ms` / `128 MB` / `$1.00` | No | **Yes** | `restore_snapshot` |
| `change_permissions` | `permission_change` | Yes | `CRITICAL` | `4000 ms` / `64 MB` / `$1.00` | No | **Yes** | `restore_permissions` |
| `deploy_production` | `production_deployment` | Yes | `CRITICAL` | `10000 ms` / `256 MB` / `$5.00` | No | **Yes** | `rollback_deployment` |
| `send_email` | `external_communication` | Yes | `HIGH` | `4000 ms` / `64 MB` / `$0.50` | Yes (`smtp.example.com`) | **Yes** | `recall_message` |
| `record_medical_decision` | `medical_decision` | Yes | `CRITICAL` | `4000 ms` / `64 MB` / `$2.00` | No | **Yes** | `amend_medical_record` |
| `issue_legal_decision` | `legal_decision` | Yes | `CRITICAL` | `4000 ms` / `64 MB` / `$2.00` | No | **Yes** | `retract_legal_decision` |
| `approve_financial_decision` | `financial_decision` | Yes | `CRITICAL` | `4000 ms` / `64 MB` / `$5.00` | No | **Yes** | `void_financial_decision` |
| `update_security_policy` | `security_policy_change` | Yes | `CRITICAL` | `4000 ms` / `64 MB` / `$1.00` | No | **Yes** | `rollback_policy_bundle` |

*(Count: 12 typed `ToolContract` entries enforced by `AutonomyToolExecutor`.)*

---

## 2. DIFC Policy Tool Registry (`walmerklx-policy/policies/tool_registry.json`)

All 36 registered tools carry **Decentralized Information Flow Control (DIFC)** integrity requirements and maximum secrecy clearances.

| Domain | Tool Name | Required Integrity | Max Secrecy Clearance |
| :--- | :--- | :---: | :---: |
| **Core / Platform** | `llm_model` | `MEDIUM` | `CONFIDENTIAL` |
| Core / Platform | `rag_retriever` | `HIGH` | `INTERNAL` |
| Core / Platform | `file_writer` | `HIGH` | `INTERNAL` |
| Core / Platform | `file_reader` | `MEDIUM` | `CONFIDENTIAL` |
| Core / Platform | `web_search` | `LOW` | `PUBLIC` |
| Core / Platform | `code_executor` | `HIGH` | `INTERNAL` |
| Core / Platform | `mcp_tool` | `MEDIUM` | `CONFIDENTIAL` |
| Core / Platform | `email_sender` | `HIGH` | `RESTRICTED` |
| Core / Platform | `database_query` | `HIGH` | `RESTRICTED` |
| Core / Platform | `none` | `LOW` | `PUBLIC` |
| Core / Platform | `chat_completion` | `MEDIUM` | `CONFIDENTIAL` |
| Core / Platform | `groq_llm` | `MEDIUM` | `CONFIDENTIAL` |
| **Finance** | `trade_executor` | `HIGH` | `RESTRICTED` |
| Finance | `order_router` | `HIGH` | `RESTRICTED` |
| Finance | `portfolio_risk` | `MEDIUM` | `CONFIDENTIAL` |
| Finance | `market_feed` | `LOW` | `PUBLIC` |
| **Medical** | `fhir_ehr_reader` | `HIGH` | `RESTRICTED` |
| Medical | `prescription_verifier` | `HIGH` | `RESTRICTED` |
| Medical | `diagnostic_classifier` | `HIGH` | `RESTRICTED` |
| Medical | `clinical_lab_query` | `HIGH` | `CONFIDENTIAL` |
| **DevSecOps** | `cicd_pipeline_runner` | `HIGH` | `INTERNAL` |
| DevSecOps | `sast_scanner` | `MEDIUM` | `INTERNAL` |
| DevSecOps | `container_builder` | `HIGH` | `INTERNAL` |
| DevSecOps | `git_push_tool` | `HIGH` | `INTERNAL` |
| **Smart City** | `grid_actuator` | `HIGH` | `RESTRICTED` |
| Smart City | `transit_dispatch_tool` | `HIGH` | `INTERNAL` |
| Smart City | `emergency_preemption_signal` | `HIGH` | `RESTRICTED` |
| **E-Commerce** | `inventory_allocator_tool` | `MEDIUM` | `INTERNAL` |
| E-Commerce | `payment_gateway_tool` | `HIGH` | `RESTRICTED` |
| E-Commerce | `order_fulfill_tool` | `MEDIUM` | `INTERNAL` |
| **Legal** | `contract_parser` | `MEDIUM` | `CONFIDENTIAL` |
| Legal | `regulatory_filing_tool` | `HIGH` | `RESTRICTED` |
| Legal | `compliance_audit_tool` | `HIGH` | `CONFIDENTIAL` |
| **Cyber Defense** | `firewall_orchestrator_tool` | `HIGH` | `RESTRICTED` |
| Cyber Defense | `honeypot_aggregator_tool` | `LOW` | `INTERNAL` |
| Cyber Defense | `siem_query_tool` | `HIGH` | `RESTRICTED` |

---

## 3. Explicitly Prohibited Tools & Sandboxing Controls

- **Blocked Arbitrary Shell Execution (`BLOCKED_SHELL_TOOLS`):** `shell`, `bash`, `sh`, `zsh`, `cmd`, `cmd.exe`, `powershell`, `pwsh`, `exec`, `eval`, `subprocess`, `os_system`, `os.system`, `terminal`, `run_shell`, `exec_command`, `python_exec`, `arbitrary_shell_exec` — plus regex blocking on tool names and command-injection arguments (`$(...)`, backticks, `&&`, `||`, `; rm -rf`).
- **SSRF / Cloud Metadata Blocking (`METADATA_HOSTS`):** Blocks `169.254.169.254`, `169.254.170.2`, `100.100.100.200`, `metadata.google.internal`, `metadata.goog`, `metadata.azure.com`, `metadata.aws.internal`, `localhost`, `127.0.0.1`, `::1`, `0.0.0.0`, `fd00:ec2::254`, and CGNAT `100.64.0.0/10`.
- **WASM Sandbox Modules (`walmerklx-tool-gateway/wasm_modules/`):** `benign_math.wasm`, `data_filter.wasm`, `infinite_loop.wasm` (timeout/fuel test module) executed inside Wasmtime (`wasm_sandbox/runner.py`).
