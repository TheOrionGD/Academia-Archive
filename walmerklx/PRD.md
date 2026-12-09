# Product Requirements Document — Walmerklx

> Status source: [README.md](README.md), [ARCHITECTURE.md](ARCHITECTURE.md), [TECH_STACK.md](TECH_STACK.md), and [TASK.md](TASK.md).

## 1. Product overview and vision

Walmerklx is a local, defense-in-depth security framework for autonomous multi-agent systems. It combines a FastAPI security mesh on port 8002, a Google ADK agent playground on port 8000, SQLite or optional MongoDB provenance storage, and an Electron 45/React 19/TypeScript desktop console.

The product vision is to give agent interactions verifiable workload identity, scoped capability, decentralized information-flow control, runtime content controls, loop and budget limits, trust evaluation, quarantine, and cryptographic audit evidence.

The current implementation is a research and laboratory prototype. It is not verified as a hosted, multi-tenant, or high-availability production service.

## 2. Problem statement

Autonomous agents can delegate work to subagents and invoke tools without sufficient attribution or intermediate authority checks. Shared credentials, missing replay protection, unvalidated tool parameters, prompt injection, runaway loops, and incomplete audit trails can allow unauthorized or harmful actions.

## 3. Objectives

1. Identify workloads and verify scoped capabilities.
2. Evaluate DIFC, tool, DLP, guardrail, trust, and budget policies before an action.
3. Contain recursive or suspicious agent behavior through limits and SOAR controls.
4. Preserve parent-linked cryptographic provenance and audit events.
5. Present live local service state through a context-isolated desktop console.

## 4. Target users and personas

| Persona | Primary need | Relevant implementation |
|---|---|---|
| Security researcher | Test identity, policy, DLP and attack behavior | Mesh APIs and attack simulation |
| AI engineer | Run registered agent swarms and inspect tool interactions | ADK playground and desktop agent views |
| System operator | Monitor health, trust, audit and quarantine state | Electron overview, diagnostics and SOAR views |
| Academic evaluator | Reproduce architecture and verification evidence | Test suites and [DELIVERABLES/](DELIVERABLES/) |

## 5. Functional requirements

| Requirement | Priority | Status | Evidence |
|---|---|---|---|
| Intercept agent requests and return allow/deny decisions | High | Implemented | `walmerklx_system/Mesh/src/main.py`, `/intercept` |
| Issue and verify scoped capabilities | High | Implemented | `Mesh/src/mesh/capability.py`, capability routes |
| Evaluate tool/DIFC policy | High | Implemented | `Mesh/src/opaf/policy.py`, `Mesh/policies/` |
| Detect and redact sensitive data | High | Implemented | `Mesh/src/security/dlp.py` |
| Detect prompt injection and guardrail violations | High | Implemented | `Mesh/src/security/guardrails.py` |
| Limit RPM, TPM and hourly spend | Medium | Implemented | `Mesh/src/gateway/token_limiter.py` |
| Detect inter-agent loops | Medium | Implemented | `Mesh/src/gateway/circuit_breaker.py` |
| Maintain Bayesian trust | Medium | Implemented | `Mesh/src/siem/trust.py` |
| Quarantine, restrict or release workloads | High | Implemented | `Mesh/src/soar/response.py` |
| Store parent-linked provenance/audit records | High | Implemented | SQLite DAG/provenance modules |
| Register and run eight agent swarms | High | Implemented in source | ADK registry and run API |
| Provide Electron desktop operational views | High | Implemented | `SOFTWARES/WalmerklxClient/src/views/` |
| Support live Gemini/Groq inference | Medium | Partially implemented/configuration-dependent | ADK wrapper and environment variables |
| Support production SPIFFE fail-closed identity | Medium | Partially implemented/configuration-dependent | SPIFFE manager and `SPIFFE_ENFORCE` |
| Support distributed MongoDB provenance | Medium | Partially implemented/configuration-dependent | Optional provenance backend |
| Provide hosted multi-tenant authentication | High | Out of scope/not implemented | No user account system detected |

## 6. Non-functional requirements

- **Platform:** Local Windows launch is the primary verified workflow.
- **Runtime:** Python 3.11–3.13, Node.js for the desktop package.
- **Security:** Context isolation, disabled renderer Node integration, sandbox mode, CSP, navigation restrictions, and typed IPC are implemented.
- **Persistence:** SQLite is the local default; MongoDB is optional.
- **Availability:** No Kubernetes, Docker, HA, or replicated deployment is verified.
- **Observability:** REST health/status, Prometheus metrics, WebSocket telemetry, SQLite audit and SIEM-oriented export are implemented.
- **Data integrity:** The UI must not fabricate operational data. Missing or failed backend data must use explicit degradation states.
- **Packaging:** electron-builder defines NSIS, portable, ZIP and unpacked Windows targets.

## 7. User stories

- As an operator, I can view live mesh and ADK status.
- As a security researcher, I can submit an attack vector and review a simulation result.
- As an administrator, I can issue or revoke a capability.
- As an auditor, I can verify DAG integrity and trace lineage.
- As an operator, I can quarantine or release an agent.
- As an engineer, I can inspect eight registered swarms and 80 subagent registry entries.
- As a developer, I can call the mesh directly over REST or MCP.

## 8. Scope and limitations

Included: local mesh, ADK registry/workflows, desktop console, SQLite state, optional MongoDB provenance, certificate and policy modules, tests and academic assets.

Not implemented or not verified: user login, tenant management, cloud SaaS deployment, mobile apps, production SSO, container/Kubernetes deployment, CI/CD, browser-independent client deployment, and independently certified benchmark guarantees.

## 9. Dependencies and constraints

- External model keys are optional for mock/offline paths but required for live provider inference.
- MongoDB and SPIFFE require external infrastructure/configuration.
- The ADK virtual environment must exist at `walmerklx_system/ADK_Playground/.venv`.
- Desktop launch scripts target Windows paths and PowerShell.
- The repository must not claim live production status from source-only evidence.

## 10. Success criteria

| Criterion | Verification |
|---|---|
| Mesh and ADK services start locally | `run_local.ps1` or `start_ecosystem.ps1` |
| Desktop build completes | `npm run build` |
| Desktop contract suite passes | `npm test` |
| Mesh tests execute | pytest under `walmerklx_system/Mesh/tests` |
| Master verification executes | `python walmerklx_system/scripts/verify_system.py` |
| Policy/identity/provenance behavior is visible | Source routes and tests |

## 11. Cross-references

- [System architecture](ARCHITECTURE.md)
- [Database schema](DATABASE_SCHEMA.md)
- [API reference](API_DOCUMENTATION.md)
- [User flows](USER_FLOW.md)
- [Acceptance criteria](ACCEPTANCE_CRITERIA.md)
- [Environment template](.env.example)
