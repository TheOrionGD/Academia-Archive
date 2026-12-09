<table align="center" width="100%">
  <tr>
    <td align="center" style="border: 2px solid #C9A227; padding: 28px; background-color: #414A4C;">
      <h1 align="center"><strong>Walmerklx</strong></h1>
      <p align="center">
        <em>Cryptographic Security Framework for Autonomous AI Agent Swarms</em>
      </p>
    </td>
  </tr>
</table>

---

<p align="center">
  <img src="SOFTWARES/WalmerklxClient/public/brand/bg-liquid-glass.jpg" alt="Walmerklx â€” Project Banner" width="100%" />
</p>

<p align="center">
  [![License](https://img.shields.io/badge/License-MIT-C9A227?style=flat-square)](LICENSE)
  [![Status](https://img.shields.io/badge/Status-Implemented%20Prototype-C0C0C0?style=flat-square)]()
  [![Technology](https://img.shields.io/badge/Built%20With-Python%20%7C%20React%20%7C%20Electron-D4AF77?style=flat-square)]()
</p>

<p align="center">
  <strong>A zero-trust, cryptographic governance and audit framework for multi-agent AI systems.</strong>
</p>

---

## 1. Project Title and Tagline

### Walmerklx

Walmerklx is a local multi-component security framework for multi-agent systems. It combines a FastAPI security sidecar, Google ADK agent swarms, cryptographic workload identity, decentralized information-flow control, dynamic trust, sandboxed tool execution, and a hashed audit ledger. The repository also provides an Electron desktop console for setup, monitoring, policy evaluation, attack simulation, provenance review, SOAR containment, and system configuration.

The project addresses the problem of granting autonomous agents access to tools and other agents while maintaining verifiable identity, constrained authority, protected data, and tamper-evident event history. Its implemented plane is intended for research, local testing, and controlled demonstration rather than as a turnkey production cloud deployment.

**Tagline:** Cryptographic governance for autonomous AI agent swarms

| Project information | Details |
|---|---|
| Project name | Walmerklx |
| Project category | Zero-trust AI security framework with desktop console |
| Primary domain | Multi-agent systems, cryptographic workload identity, DIFC, auditability |
| Development status | Implemented prototype with source-verified local workflows |
| Primary language | Python and TypeScript |
| Main framework | FastAPI, Google Agent Development Kit, React, Electron |
| Repository | https://github.com/TheOrionGD/Walmerklx |
| License | MIT |

### Project identity

Walmerklx differs from a generic AI chat application because it treats agent-to-agent and agent-to-tool interactions as security-sensitive operations. Every request can pass through identity checks, capability validation, DIFC policy evaluation, DLP scanning, prompt guardrails, loop detection, rate limiting, WebAssembly sandboxing, and Merkle-DAG audit logging.

The primary objective is to provide a verifiable enforcement and observability plane around autonomous agents. The intended environment is a Windows-based local or laboratory deployment for security engineering, agent governance research, demonstrations, academic evaluation, and system integration testing.

The repository represents a desktop application, two backend services, a security test suite, research assets, and supporting documentation. It is not a standalone mobile or web SaaS application.

### Project objectives

1. Enforce workload identity and scoped authorization for autonomous agents.
2. Apply decentralized information-flow and tool-clearance policies at runtime.
3. Detect prompt attacks, secret disclosure, runaway loops, token abuse, and shadow workloads.
4. Preserve cryptographic, traceable provenance for policy decisions and agent activity.

---

## 2. Visual Showcase

### Primary application preview

![Primary application preview](SOFTWARES/WalmerklxClient/public/brand/bg-liquid-glass.jpg)

*Figure 1: Liquid-glass visual identity used by the Walmerklx desktop console.*

### Additional visual references

| Preview | Description |
|---|---|
| ![Screenshot 1](walmerklx_system/ADK_Playground/docs/archi.png) | Trifecta agent swarm architecture and human-in-the-loop routing. |
| ![Screenshot 2](figures/9.1.png) | Research-asset chart comparing attack success and detection rates. |
| ![Screenshot 3](SOFTWARES/WalmerklxClient/src/assets/hero.png) | Abstract application artwork retained in the desktop source tree. |

### Architecture preview

![System architecture](walmerklx_system/ADK_Playground/docs/archi.png)

*Figure 2: Verified research diagram showing a routed multi-agent educational workflow.*

### Visual asset information

- Main interface: The desktop console uses a dark or light liquid-glass theme with a persistent sidebar and operational header.
- Navigation: Fourteen source-defined screens cover setup, overview, agents, topology, connections, policy, identity, attacks, provenance, SOAR, configuration, audit, diagnostics, and settings.
- Primary workflow: Start the backends, verify health, inspect live state, execute or configure operations, and review provenance or quarantine results.
- Responsive behavior: The Electron window has fixed minimum dimensions and is primarily designed for desktop use.
- Design characteristics: Glass surfaces, restrained slate and steel-blue palettes, crimson security accents, mono-style operational labels, and theme-aware topology rendering.

> The repository does not contain a complete captured desktop-session screenshot set. The previews above use existing brand and research assets rather than fabricated UI imagery.

---

## 3. About the Project

### Project overview

Walmerklx originated as a security framework and research implementation for protecting agentic AI systems. The repository contains an operational mesh on port 8002, an ADK multi-agent playground on port 8000, and an Electron/React desktop client that connects to both services.

The practical problem is that autonomous agents may hold ambient credentials, invoke tools indirectly, delegate authority across multiple hops, or generate sensitive data. Conventional application logs and static API authentication do not establish a complete cryptographic and semantic authorization trail.

The implemented solution combines identity and capability issuance with runtime interception. Interactions are checked against policy, limits, secrecy and integrity labels, trust state, revocation state, loop state, and content constraints. The result is emitted as structured decisions and, where applicable, appended to SQLite or MongoDB-backed provenance and audit components.

### Problem statement

Multi-agent systems introduce a chain-of-custody problem across non-human identities. A request may pass from a root agent to a subagent and from that subagent to a tool or external service. Without scoped credentials and intermediate policy decisions, the final action can exceed the original user's authority.

Additional challenges include:

- High-dimensional tool invocations that cannot be controlled by simple role checks alone.
- Prompt injection and indirect content that may alter agent behavior.
- Recursive or ping-pong agent communication that can consume budgets or loop indefinitely.
- Secret leakage in prompts, responses, and telemetry.
- Incomplete forensic evidence when a decision is only represented as an application log.

### Proposed solution

The mesh sidecar provides central interception and enforcement APIs, while the ADK server provides eight registered domain swarms with ten registry entries per swarm. The desktop client presents these systems as operational views and can submit bounded actions to the mesh or ADK backend.

The execution model uses FastAPI routes for HTTP and WebSocket traffic, SQLite for local operational state and audit storage, optional MongoDB for provenance persistence, and an Electron main/preload/renderer boundary for desktop process isolation.

### Target audience

| Audience | Requirement | Relevant functionality |
|---|---|---|
| Security researchers | Test identity, policy, sandbox, and DLP behavior | Mesh endpoints, attack simulator, Merkle-DAG audit |
| AI engineering teams | Govern agent delegation and tool invocation | MCP gateway, capabilities, DIFC and trust engine |
| Academic evaluators | Verify architecture and security experiments | Documentation, tests, research assets, benchmark scripts |
| System administrators | Observe health and containment state locally | Desktop overview, diagnostics, SOAR and audit views |

### Project scope

**Included in the current implementation**

- FastAPI security mesh and desktop-operable REST/WebSocket APIs.
- Eight domain swarms with eighty registered subagent entries in the ADK registry.
- Electron desktop console with setup, monitoring, attack, policy, identity, and audit views.
- SQLite audit and provenance components with an optional MongoDB provenance backend.
- X.509/SPIFFE identity support, capability management, DLP, guardrails, SOAR, and Wasmtime sandbox modules.

**Partially implemented**

- Live external LLM inference depends on API credentials and provider availability.
- Production SPIFFE enforcement and distributed MongoDB operation depend on deployment configuration.
- Packaging scripts are present, while no prebuilt release directory is confirmed in the source snapshot.

**Outside the current implementation**

- Hosted multi-tenant SaaS operation and cloud account management.
- Mobile clients.
- A confirmed Kubernetes, Docker, or CI/CD deployment environment.
- A browser deployment independent of the Electron boundary.

### Current implementation status

The source tree contains implemented backend, frontend, desktop, cryptographic, and test modules. Runtime status should be treated as **local prototype / research implementation**. The strongest verified evidence is source structure and automated tests, with live external providers and distributed infrastructure remaining environment-dependent.

---

## 4. Why This Project Matters

### Practical problem

Agentic systems can combine model reasoning with real operational authority. A prompt is not merely text: it can influence tool calls, network access, financial workflows, clinical recommendations, or security controls. The application therefore needs enforcement boundaries that do not depend exclusively on model behavior.

### Existing challenges

1. **Ambient authority:** Broad API credentials can allow agents to act outside their original delegated scope.
2. **Opaque delegation:** Existing logs may show final actions but not every intermediate authorization decision.
3. **Runtime model uncertainty:** Guardrails must operate even when model output or tool parameters are malformed or adversarial.
4. **Operational containment:** A dangerous agent or runaway loop requires progressively stronger, auditable response states.

### Project approach

Walmerklx places policy and verification at system boundaries. The mesh validates identity and request structure, checks limits and policy, applies content controls, and emits an audit decision. The desktop client displays the resulting state without fabricating missing backend data.

Important implementation decisions include local-first SQLite defaults, optional MongoDB provenance, context-isolated Electron IPC, typed backend-facing client code, explicit degradation states, and a direct 30-vector attack catalog for security testing.

### Expected benefits

| Area | Expected benefit | Implementation evidence |
|---|---|---|
| Authorization | Actions are bounded by capability and DIFC checks | Capability, capability verification, and policy modules |
| Auditability | Security decisions can be linked to parent and derived records | SHA3-256 DAG logger and provenance APIs |
| Containment | Repeated, suspicious, or shadow behavior can be restricted | Circuit breaker, SOAR quarantine, and shadow discovery |
| Usability | Operators can inspect security state through a desktop console | Electron/React views and live backend polling |

### Limitations and practical considerations

Security guarantees depend on correct configuration of certificates, policy files, provider credentials, and runtime isolation. SQLite can protect local operation but is not a distributed consensus or high-availability audit ledger. MongoDB support is optional and requires reachable infrastructure. The included 30-vector suite is a repository benchmark, not proof against every real-world attack.

---

## 5. Key Features

### Feature 01 â€” Zero-Trust Security Mesh

**Purpose:** Intercept and govern agent interactions.

**Description:** The FastAPI mesh exposes interception, MCP, OpenAI-compatible chat, status, metrics, policy, identity, provenance, SOAR, and telemetry routes.

**How it works:**

1. The caller submits an HTTP, MCP, or chat request.
2. The interceptor runs identity, capability, policy, DLP, guardrail, budget, and loop checks.
3. The resulting decision is returned and may be written to the audit ledger.

**Technical implementation:** `walmerklx_system/Mesh/src/main.py`, `proxy/interceptor.py`, FastAPI, Pydantic.

**User benefit:** Security checks are reusable across agent and tool interactions rather than embedded in one model workflow.

**Implementation status:** Implemented; backend runtime dependencies and provider availability vary.

### Feature 02 â€” X.509, SPIFFE, and Capability Identity

**Purpose:** Replace ambient authority with verified workload identity.

**Description:** Certificate utilities, a workload registry, capability issuance, capability verification, and optional SPIFFE support establish or check non-human identities.

**How it works:**

1. Workload identities are represented by certificates and registry records.
2. Scoped capabilities are issued or delegated.
3. Interception verifies the caller and capability before access.

**Technical implementation:** `mesh/cert_manager.py`, `mesh/spiffe_cert_manager.py`, `mesh/capability.py`, `certs/`.

**User benefit:** Requests can be attributed to a workload and constrained by scope.

**Implementation status:** Implemented and covered by identity-focused tests.

### Feature 03 â€” DIFC Policy Evaluation

**Purpose:** Restrict information movement according to integrity and secrecy labels.

**Description:** The mesh includes policy evaluation and a tool registry for checking registered tool classifications.

**How it works:**

1. The source, destination, and data labels are supplied.
2. The policy evaluator compares tool and agent clearance.
3. The call is allowed or denied with a structured result.

**Technical implementation:** `Mesh/src/opaf/policy.py`, `Mesh/policies/difc_lattice.rego`, `Mesh/policies/tool_registry.json`.

**User benefit:** Sensitive data cannot move to a tool or agent outside the configured lattice.

**Implementation status:** Implemented.

### Feature 04 â€” MCP and Tool Security

**Purpose:** Inspect tool invocations instead of forwarding raw parameters.

**Description:** The MCP gateway validates JSON-RPC methods and sanitizes tool arguments for command injection, traversal, SQL injection, SSRF, and schema violations.

**How it works:**

1. An MCP or chat request is parsed.
2. Tool parameters are schema-checked and pattern-scanned.
3. A JSON-RPC or HTTP error is returned when policy fails.

**Technical implementation:** `gateway/mcp_gateway.py`, `security/dlp.py`, `security/guardrails.py`.

**User benefit:** Dangerous tool parameters can be blocked before execution.

**Implementation status:** Implemented.

### Feature 05 â€” Dynamic Trust and SOAR

**Purpose:** Adjust trust and containment based on observed behavior.

**Description:** A Bayesian trust engine records evidence, updates agent trust state, and feeds progressive SOAR actions.

**How it works:**

1. Request and policy outcomes contribute evidence.
2. Trust values are stored and exposed through APIs.
3. An operator or automation path can quarantine or release an agent.

**Technical implementation:** `siem/trust.py`, `soar/response.py`, `Mesh/src/security/risk.py`.

**User benefit:** Enforcement can escalate from monitoring to restriction or quarantine.

**Implementation status:** Implemented; automatic policy thresholds require configuration.

### Feature 06 â€” Causal Provenance and Merkle Audit

**Purpose:** Preserve a verifiable chain of decisions and derived data.

**Description:** A SHA3-256 parent-linked DAG records audit events, supports verification and tracing, and can expose Merkle proofs.

**How it works:**

1. A request or decision produces a provenance node.
2. The node links to a parent and is appended to the ledger.
3. Verification walks or queries the ledger for integrity evidence.

**Technical implementation:** `audit/dag_logger.py`, `audit/verifier.py`, `security/provenance.py`, SQLite/MongoDB.

**User benefit:** Operators can investigate which event and policy decision preceded an outcome.

**Implementation status:** Implemented with local SQLite and optional MongoDB support.

### Feature 07 â€” Multi-Agent Swarm Registry

**Purpose:** Coordinate domain-specific agent workflows.

**Description:** The ADK playground registers eight domain swarms and exposes agent metadata and subagent graphs.

**How it works:**

1. The playground imports each swarm application.
2. `/api/agents` returns registered agents and subagent entries.
3. `/api/run` creates or resumes an execution session.

**Technical implementation:** `ADK_Playground/playground_server.py`, eight agent packages, Google ADK.

**User benefit:** Different educational, finance, medical, cyber, legal, DevSecOps, supply-chain, and smart-city workflows share one server.

**Implementation status:** Implemented in source; live model behavior requires provider configuration.

### Feature 08 â€” Electron Desktop Console

**Purpose:** Provide a local operational interface.

**Description:** Electron v45, React 19, and TypeScript provide a context-isolated desktop console with setup and fourteen operational routes.

**How it works:**

1. The renderer polls mesh and ADK health.
2. Views call typed APIs and IPC handlers.
3. Live transport state is shown directly without silent fake fallback data.

**Technical implementation:** `SOFTWARES/WalmerklxClient/electron/`, `src/views/`, `src/services/`.

**User benefit:** Operators can inspect and control the local ecosystem from one desktop application.

**Implementation status:** Implemented and covered by source contract tests.

### Feature inventory

| Feature | Module | Status | Verification evidence |
|---|---|---|---|
| Security interception | Mesh proxy and gateway | Implemented | Mesh source and test files |
| Workload identity | Mesh identity and certificates | Implemented | PKI and SPIFFE test modules |
| DIFC policy | OPA policy and tool registry | Implemented | Rego and JSON sources |
| MCP/tool firewall | MCP gateway and DLP | Implemented | Gateway and security modules |
| Dynamic trust/SOAR | Trust, risk and SOAR | Implemented | Mesh API and test modules |
| Provenance/audit | DAG and provenance modules | Implemented | SQLite/MongoDB tests |
| ADK swarm registry | Playground server | Implemented | Registry data and run routes |
| Desktop operations | Electron/React client | Implemented | View source and contract tests |

### Supporting capabilities

- 30-vector repository attack catalog and simulation endpoints.
- WebAssembly execution sandbox with wasmtime.
- Circuit-breaker and ping-pong loop detection.
- Dark and light liquid-glass theme tokens.
- Prometheus metrics, WebSocket telemetry, CEF/OpenTelemetry-oriented export support.

---

## 6. How It Works

### System execution overview

The preferred local launch starts the Python mesh and ADK servers, verifies their health endpoints, builds the desktop renderer, and opens Electron. The desktop client polls both backends and uses typed HTTP/IPC services to display state.

### Primary execution lifecycle

```mermaid
flowchart TD
    A["Launch ecosystem script"] --> B["Start Mesh on port 8002"]
    A --> C["Start ADK playground on port 8000"]
    B --> D["Load certificates, policy, SQLite and optional MongoDB"]
    C --> E["Register eight swarms and eighty subagent entries"]
    D --> F["Build and open Electron client"]
    E --> F
    F --> G["User or system submits request"]
    G --> H["Validate identity, capability and input"]
    H --> I["Evaluate DIFC, DLP, guardrails, limits and trust"]
    I --> J["Allow, deny, redact, sandbox or quarantine"]
    J --> K["Write decision and provenance"]
    K --> L["Display response in desktop or API client"]
```

*This lifecycle describes the implemented source-level orchestration; live provider behavior remains external.*

### Request processing

1. **Input:** HTTP JSON, MCP JSON-RPC, chat-completion-style input, or desktop IPC.
2. **Validation:** Pydantic models and mesh-specific parameter or identity validation.
3. **Processing:** Identity, capability, DIFC, DLP, guardrails, gateway limits, trust, and SOAR modules.
4. **Persistence:** SQLite audit/provenance files or optional MongoDB provenance documents.
5. **Response:** JSON status, structured errors, provenance identifiers, or WebSocket telemetry.
6. **Error handling:** HTTP status/detail responses, transport timeouts, and explicit client degradation states.

### Component interaction

The desktop renderer communicates with the Electron main process through a limited `contextBridge` API. The main process performs HTTP requests to the mesh and ADK services and exposes backend status and configuration IPC handlers. The mesh and ADK services are separate Python processes. The mesh does not require the desktop client and can be accessed directly by API clients.

### Data lifecycle

Agent metadata and execution sessions are held by the ADK playground. Mesh decisions and security data are recorded through SQLite-backed managers. Provenance nodes can use SQLite or MongoDB according to configuration. The desktop stores setup completion, theme preference, and selected backend URLs in renderer local storage or process configuration.

### Failure handling

The Electron client distinguishes disconnected, unavailable, stale, empty, and unverified states where a view has degraded data handling. Backend HTTP calls time out after 8 seconds by default and return structured errors. The main process falls back from a running Vite server to the built renderer. Missing API credentials or unavailable providers do not imply that a mock success occurred.

---

## 7. Technology Stack

### Technology overview

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Language | Python | 3.11â€“3.13 | Mesh, ADK, cryptography and tests |
| Frontend | React | 19.3.1 | Desktop renderer components |
| Desktop | Electron | 45.0.0 | Main, preload, and renderer process host |
| Desktop build | TypeScript | 6.0.3 | Strict desktop and IPC implementation |
| Bundler | Vite | 8.3.4 | Renderer development and production assets |
| Backend | FastAPI | requirements/manifest | Security mesh and ADK HTTP APIs |
| ADK | Google ADK | pyproject dependency | Multi-agent workflow runtime |
| Database | SQLite | Python standard library | Local audit and operational persistence |
| Optional database | MongoDB / PyMongo | manifest dependency | Provenance persistence |
| Sandbox | wasmtime | requirements | Isolated tool execution |
| Testing | pytest and Node test | manifest/test files | Python and desktop contract verification |
| Deployment | PowerShell and batch launchers | Windows scripts | Local orchestration and desktop packaging |

### Programming languages

Python implements the mesh and agent backend. TypeScript/TSX implements the Electron main process, preload bridge, and React renderer. CSS implements the liquid-glass theme. PowerShell and batch files coordinate Windows startup and setup. JSON and Rego contain configuration and policy data.

### Frontend technologies

The desktop uses React function components, local component state, local storage, typed API wrappers, WebSocket subscriptions, Lucide icons, and Vite. Styling is primarily in `src/index.css` and `src/App.css`.

### Backend technologies

FastAPI and Uvicorn serve the mesh and ADK playground. Pydantic validates HTTP request models. Google ADK executes registered agent workflows. Presidio and other optional libraries support sensitive-data processing in domain agents.

### Database and storage

SQLite stores or initializes audit, capability, trust, nonce, and provenance-related state. MongoDB is supported for provenance by environment configuration. The desktop uses local storage for theme and setup preferences. No Prisma schema or relational migration framework is present.

### External integrations

| Integration | Purpose | Connection method | Status |
|---|---|---|---|
| Google Gemini API | LLM inference | Google GenAI environment configuration | Optional |
| Groq API | LLM inference | Groq environment configuration | Optional |
| MongoDB / Atlas | Provenance persistence | `MONGODB_URI` / `MONGO_URI` | Optional |
| SPIFFE/SPIRE | Workload identity | SPIFFE endpoint socket | Configurable |
| MCP clients | Tool and resource invocation | `/mcp/v1/rpc` JSON-RPC | Implemented |

### Development and build tools

The desktop package uses npm scripts and electron-builder for NSIS, portable, ZIP, and unpacked Windows outputs. Oxlint is configured for linting. Python uses pytest and the repository's `verify_system.py` orchestration script.

---

## 8. Application Preview

### Interface overview

The desktop application opens in setup mode until setup is completed or a standalone setup window is launched. It then presents a 260-pixel sidebar, an operational header, and a scrollable active view. The desktop source defines setup, overview, agents, topology, connection, policy, identity, attacks, provenance, SOAR, configuration, audit, diagnostics, and settings screens.

### Setup and onboarding

![Interface preview](SOFTWARES/WalmerklxClient/public/brand/logo.jpg)

**Purpose:** Configure the local workspace and verify readiness.

**Main elements:**
- Workspace directory selection
- SPIFFE trust-domain settings
- DIFC posture and setup-mode controls
- Backend readiness feedback

**User interaction:** The setup view saves completion state locally and transitions to system overview.

### System overview

![Interface preview](figures/9.1.png)

**Purpose:** Show backend health and security-operation status.

**Main elements:**
- Mesh and ADK online indicators
- DAG integrity state
- Quarantine count
- Telemetry and refresh controls

**User interaction:** The overview polls the mesh and ADK services and refreshes live status.

### Agent topology

![Interface preview](walmerklx_system/ADK_Playground/docs/archi.png)

**Purpose:** Represent the registered swarm and subagent topology.

**Main elements:**
- Swarm nodes
- Subagent relationships
- Theme-aware canvas rendering
- Registry-backed metadata

**User interaction:** Operators inspect topology and agent registry data received from the backend.

### Responsive behavior

The Electron window is configured with desktop minimum sizes and a fixed sidebar. Tablet or mobile adaptation is not an implemented target.

### Non-visual project preview

The mesh can also be inspected directly through REST endpoints such as `/health`, `/api/system/status`, `/api/mesh/swarms`, `/api/dag/events`, and `/metrics`, plus the WebSocket endpoint `/ws/telemetry`.

---

## 9. Getting Started

### Prerequisites

Ensure the following are installed:

| Requirement | Minimum version | Purpose |
|---|---|---|
| Windows | Windows 10/11 | Verified launcher behavior and Electron packaging |
| Python | 3.11 | Mesh and ADK runtime; repository supports `<3.14` |
| Node.js | Compatible with Electron/Vite dependencies | Desktop build and npm scripts |
| npm | Included with Node.js | Install and run desktop dependencies |
| PowerShell | Windows PowerShell or PowerShell 7 | Ecosystem launch scripts |

### Clone the repository

```bash
git clone https://github.com/TheOrionGD/Walmerklx.git
cd Walmerklx
```

### Install dependencies

Create the ADK virtual environment used by the launcher:

```powershell
py -3.11 -m venv walmerklx_system\ADK_Playground\.venv
.\walmerklx_system\ADK_Playground\.venv\Scripts\python.exe -m pip install --upgrade pip
.\walmerklx_system\ADK_Playground\.venv\Scripts\python.exe -m pip install -r walmerklx_system\Mesh\requirements.txt
.\walmerklx_system\ADK_Playground\.venv\Scripts\python.exe -m pip install -e walmerklx_system\ADK_Playground
```

Install desktop dependencies:

```powershell
cd SOFTWARES\WalmerklxClient
npm ci
cd ..\..
```

### Environment configuration

Copy the examples and configure provider credentials only when live inference or optional integrations are required:

```powershell
Copy-Item .env.example .env
Copy-Item walmerklx_system\ADK_Playground\.env.example walmerklx_system\ADK_Playground\.env
```

```env
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
MONGODB_URI=mongodb://127.0.0.1:27017
MONGODB_DB=walmerklx
WALMERKLX_MESH_URL=http://127.0.0.1:8002
WALMERKLX_PLAYGROUND_URL=http://127.0.0.1:8000
WALMERKLX_WS_URL=ws://127.0.0.1:8002/ws/telemetry
```

| Variable | Required | Purpose |
|---|---|---|
| `GEMINI_API_KEY` or `GOOGLE_GENAI_API_KEY` | No for mock/offline paths | Live Gemini model inference |
| `GROQ_API_KEY` | No for mock/offline paths | Live Groq model inference |
| `MONGODB_URI` | No | Optional provenance persistence |
| `WALMERKLX_MESH_URL` | No | Desktop mesh endpoint override |
| `WALMERKLX_PLAYGROUND_URL` | No | Desktop ADK endpoint override |

Never commit real credentials or secrets.

### Database setup

SQLite databases are initialized by the mesh modules; no migration command is configured in the repository. MongoDB is optional and is selected by `PROVENANCE_BACKEND=mongodb` and the matching MongoDB environment variables.

```powershell
$env:PROVENANCE_BACKEND="sqlite"
```

### Start the development environment

Launch the local ecosystem:

```powershell
.\run_local.bat
```

For a unified PowerShell launcher:

```powershell
.\run_local.ps1
```

To launch only the setup wizard:

```powershell
.\run_setup.bat
```

### Build the application

```powershell
cd SOFTWARES\WalmerklxClient
npm run build
npm run dist:all
```

### Run tests

```powershell
cd SOFTWARES\WalmerklxClient
npm test
cd ..\..

python walmerklx_system\scripts\verify_system.py
& .\walmerklx_system\ADK_Playground\.venv\Scripts\python.exe -m pytest walmerklx_system\Mesh\tests walmerklx_system\ADK_Playground\tests -v
```

### Verify installation

The mesh health endpoint should respond at `http://127.0.0.1:8002/health`. The agent registry should respond at `http://127.0.0.1:8000/api/agents`. The desktop header should report the mesh and ADK status from live polling.

### Troubleshooting

| Problem | Possible cause | Resolution |
|---|---|---|
| Virtual environment not found | `.venv` was not created | Create it at `walmerklx_system\ADK_Playground\.venv` |
| Port 8000 or 8002 conflict | Another process is listening | Stop the specific process or use `-KillExisting` where supported |
| ADK API unavailable | Provider or dependency configuration | Check the ADK terminal and `.env.example` variables |
| Desktop shows unavailable | Backend not running or endpoint changed | Start both backends and inspect Settings endpoints |
| MongoDB connection failure | URI or service unavailable | Use SQLite for local provenance or start MongoDB |

---

## 10. How to Use

### Initial access

Open the desktop application. If setup is incomplete, the Setup & Onboarding view opens. Otherwise, the desktop starts at System Overview.

### Authentication workflow

The desktop and local API paths do not implement an account login workflow in the reviewed source. Security workload identity is established through certificate/SPIFFE and capability mechanisms in the mesh. Human user authentication is outside the current implementation.

### Main application workflow

1. Start the mesh and ADK services.
2. Open the desktop console and verify both status indicators.
3. Browse registered agents or submit a bounded connection/interception request.
4. Inspect policy, trust, provenance, SOAR, and audit views.
5. Export or review available activity data.

### Agent Registry

**Purpose:** Inspect registered domain swarms and subagents.

**Instructions:**

1. Open **Agent Registry**.
2. Select or search for a swarm.
3. Inspect subagent roles and registry metadata.
4. Use the topology view for relationship context.

**Expected output:** Eight registered swarms with ten subagent entries per registry entry.

**Error handling:** If the ADK API is unavailable, the view reports an unavailable or disconnected state rather than invented agents.

### Connection Manager

**Purpose:** Submit an interaction to the security interception pipeline.

**Instructions:**

1. Open **Connection Manager**.
2. Select or enter source and destination workloads.
3. Submit the tool or request through the live `/intercept` operation.
4. Review the returned decision and provenance information.

**Expected output:** A structured allow or deny response and, when successful, audit-related identifiers.

**Error handling:** Invalid payloads, unavailable services, and policy denials return explicit errors.

### Role-based operations

| Role | Available actions | Restrictions |
|---|---|---|
| Operator | Inspect status, topology, audit and SOAR state | Cannot bypass mesh policy |
| Security administrator | Issue capabilities, quarantine agents, evaluate policy | Requires valid backend/API configuration |
| Agent workflow | Submit tool or inter-agent requests | Limited by identity, capabilities and DIFC |
| External client | Call documented REST/MCP endpoints | No desktop-only state assumptions |

### Common usage scenarios

**Scenario 1 â€” Local security validation**

Start the mesh and desktop client, open Attack Simulation, submit a repository attack vector, and compare the result with the audit ledger.

**Scenario 2 â€” Agent registry inspection**

Start the ADK server, open Agent Registry, verify that a swarm and subagent set are returned, and inspect the topology representation.

### Ending a session

Close the Electron window to end the desktop session. Stop the corresponding PowerShell terminals or processes to stop the mesh and ADK backends. Quarantined agents remain recorded in backend state until released or restarted according to the implementation and persistence configuration.

---

## 11. Project Highlights

### Engineering highlights

- **Context isolation:** Electron uses `contextIsolation`, disabled renderer Node integration, sandboxing, CSP, navigation control, and a preload bridge.
- **Defense in depth:** The mesh combines identity, capability, policy, DLP, guardrails, limits, trust, loop, provenance, and sandbox controls.
- **Local-first operations:** SQLite and Windows launch scripts support a laboratory deployment without an external database.
- **Evidence over fabrication:** The desktop governance rules prohibit fabricated operational data and require explicit degradation states.

### Important implementation decisions

| Decision | Reason | Technical impact |
|---|---|---|
| Separate mesh and ADK processes | Distinguish enforcement from agent orchestration | Independent ports and health checks |
| Electron preload bridge | Reduce renderer privilege | Typed IPC and no direct raw IPC exposure |
| SQLite default persistence | Simplify local operation | Portable but not distributed consensus storage |
| Optional MongoDB provenance | Support larger or remote provenance deployments | Additional dependency and configuration |

### Distinctive capabilities

The project combines cryptographic audit, decentralized information-flow control, DLP, agent loop prevention, dynamic trust, SOAR, and MCP tool inspection in one repository. It also exposes these capabilities through a desktop security console.

### Engineering challenges

The implementation integrates heterogeneous systems: Python security modules, Google ADK agents, TypeScript process isolation, live provider APIs, SQLite, optional MongoDB, cryptographic certificates, and Windows desktop packaging. Configuration and dependency compatibility are consequently significant operational concerns.

### Implementation status summary

| Area | Status | Notes |
|---|---|---|
| Backend source | Implemented | Multiple FastAPI services and modules |
| Desktop source | Implemented | Fourteen source-defined views |
| Local startup | Configured | Requires Windows, Python virtual environment and npm dependencies |
| Automated tests | Present | Mesh, ADK, and desktop contract suites |
| Hosted deployment | Not confirmed | No Docker, Kubernetes or CI pipeline detected |

---

## 12. Technical Overview

### Project structure

```text
Walmerklx/
â”œâ”€â”€ .env.example
â”œâ”€â”€ README.md
â”œâ”€â”€ ACCEPTANCE_CRITERIA.md
â”œâ”€â”€ ARCHITECTURE.md
â”œâ”€â”€ API_DOCUMENTATION.md
â”œâ”€â”€ DATABASE_SCHEMA.md
â”œâ”€â”€ run_local.ps1
â”œâ”€â”€ run_setup.ps1
â”œâ”€â”€ start_ecosystem.ps1
â”œâ”€â”€ SOFTWARES/
â”‚   â”œâ”€â”€ rules.json
â”‚   â””â”€â”€ WalmerklxClient/
â”‚       â”œâ”€â”€ electron/
â”‚       â”œâ”€â”€ src/
â”‚       â”œâ”€â”€ test/
â”‚       â”œâ”€â”€ package.json
â”‚       â””â”€â”€ electron-builder.json
â”œâ”€â”€ walmerklx_system/
â”‚   â”œâ”€â”€ Mesh/
â”‚   â”‚   â”œâ”€â”€ src/
â”‚   â”‚   â”œâ”€â”€ policies/
â”‚   â”‚   â”œâ”€â”€ tests/
â”‚   â”‚   â””â”€â”€ requirements.txt
â”‚   â”œâ”€â”€ ADK_Playground/
â”‚   â”‚   â”œâ”€â”€ agents/
â”‚   â”‚   â”œâ”€â”€ mcp_server/
â”‚   â”‚   â”œâ”€â”€ tests/
â”‚   â”‚   â””â”€â”€ playground_server.py
â”‚   â”œâ”€â”€ attacks/
â”‚   â”œâ”€â”€ certs/
â”‚   â””â”€â”€ scripts/
â”œâ”€â”€ certs/
â”œâ”€â”€ DELIVERABLES/
â””â”€â”€ figures/
```

### Module responsibilities

| Module | Responsibility | Main implementation |
|---|---|---|
| Mesh API | Security enforcement and observability routes | `walmerklx_system/Mesh/src/main.py` |
| Interceptor | Pipeline for request policy decisions | `walmerklx_system/Mesh/src/proxy/interceptor.py` |
| Identity/capability | Certificates and scoped authorization | `walmerklx_system/Mesh/src/mesh/` |
| Governance | DIFC policy, DLP and guardrails | `walmerklx_system/Mesh/src/opaf/`, `security/` |
| Audit/provenance | Merkle DAG and lineage records | `walmerklx_system/Mesh/src/audit/`, `security/provenance.py` |
| Agent runtime | Domain swarms and execution sessions | `walmerklx_system/ADK_Playground/` |
| Desktop | Operational interface and IPC | `SOFTWARES/WalmerklxClient/` |

### Internal architecture

The mesh separates gateway, security, mesh identity, provenance, SOAR, SIEM, OPA, and WebAssembly modules. The ADK playground imports eight applications and exposes registry/run APIs. The desktop follows Electron main/preload/renderer separation and typed service-layer boundaries.

### Data flow

A desktop or API request enters the mesh or ADK service. Mesh requests pass through identity and policy modules and are persisted or returned. ADK requests run an agent workflow and retain session state in process memory. Audit and provenance modules append records to local or external stores.

### API interaction

The desktop calls mesh endpoints for health, status, trust, policy, attack, provenance, SOAR, audit, and telemetry, and ADK endpoints for agent registry and execution. WebSocket telemetry uses `ws://127.0.0.1:8002/ws/telemetry`.

### Database interaction

SQLite modules use direct `sqlite3` connections and WAL-oriented utilities. Capability, nonce, trust, audit, and provenance components initialize local databases. MongoDB uses a provenance-store adapter only when configured.

### State and processing

Backend execution sessions are mostly in-memory or local database-backed. The desktop maintains screen state, setup state, theme, and backend status. Active WebSocket and polling subscriptions are cleaned up in React effects.

### Configuration management

Configuration comes from environment files, process environment variables, Rego/JSON policy files, certificate registries, and desktop IPC settings. The `.env.example` files are templates and do not contain valid real credentials.

### Important implementation constraints

Live Google/Groq inference, production SPIFFE, distributed MongoDB, Windows Electron packaging, and external SIEM integrations require additional deployment and credential setup. The repository is local-first and does not establish a complete cloud control plane.

---

## 13. Security and Reliability

### Authentication

The mesh implements workload identity utilities, X.509 certificate management, SPIFFE integration, DIDs, capability issuance, and capability verification. A desktop end-user login system is not implemented.

### Authorization

Capabilities, DIFC policy, tool clearance, trust state, and SOAR quarantine contribute to authorization decisions. Exact enforcement depends on policy files and whether the runtime is configured in strict production mode.

### Input validation

FastAPI/Pydantic validates request models. The MCP gateway validates JSON-RPC structures and tool parameters. DLP and guardrail modules inspect content for secrets and injection patterns.

### Secret management

Secrets are expected to be supplied through environment variables or `.env` files excluded from committed configuration. The repository examples contain placeholders only. Certificate private keys and credentials must not be exposed or committed.

### Data protection

The system provides DLP redaction, PII handling modules, certificate-based identity, capability scoping, and content guardrails. Protection is not guaranteed if provider, database, or certificate configuration is incomplete.

### Error handling

The Electron main process converts network and HTTP failures to structured result objects. React views use degradation states. Mesh routes return FastAPI status and detail fields for invalid or denied operations.

### Dependency security

The desktop contract test verifies Electron isolation settings and restricted preload exposure. A repository-wide dependency audit or pinned-lock audit for every Python package is not confirmed.

### Reliability considerations

Local SQLite concurrency utilities use busy timeout and WAL-oriented configuration. Circuit breakers and loop detection are implemented. Health endpoints and WebSocket status exist, but production graceful-shutdown, HA, retry, and backup policies are not fully documented.

### Known limitations

- Optional provider credentials and external services are required for live inference.
- No confirmed production high-availability deployment.
- No evidence of a full browser/mobile authentication system.
- Security benchmark numbers in research assets should not be interpreted as independently certified guarantees.
- SQLite provenance and audit state are local until explicitly integrated with distributed storage.

---

## 14. Testing and Deployment

### Testing strategy

Testing is organized into desktop contract tests, Mesh pytest modules, and ADK pytest modules. `verify_system.py` provides broader subsystem verification for runtime, PKI, swarm registry, sandbox, DAG, and attack coverage.

### Test inventory

| Test area | Framework or method | Coverage | Verification status |
|---|---|---|---|
| Desktop security/contracts | Node `node:test` | CSP, IPC, themes, views, governance | Configured in `npm test` |
| Mesh behavior | pytest | Identity, API, concurrency, provenance, SPIFFE, stages | Test modules present |
| ADK agents | pytest | Agent and live workflow behavior | Test modules present |
| System verification | Python script | Runtime, PKI, swarms, WASM, DAG, attacks | Script present |

### Execute tests

```bash
cd SOFTWARES/WalmerklxClient
npm test

cd ../..
python walmerklx_system/scripts/verify_system.py
```

### Build verification

```bash
cd SOFTWARES/WalmerklxClient
npm run build
npm run dist:all
```

### CI/CD

No `.github/workflows` directory or other CI configuration was detected in the repository snapshot. Test and build commands are currently script-based and require a local runner.

### Deployment architecture

The configured local deployment uses Windows processes: the mesh on port 8002, ADK on port 8000, Vite on port 5173 for development, and Electron for the desktop shell. electron-builder defines NSIS, portable, ZIP, and unpacked Windows targets.

### Deployment procedure

1. Install the Python and Node prerequisites and create the configured virtual environment.
2. Configure `.env` values and optional MongoDB/SPIFFE settings.
3. Start the mesh and ADK services through `run_local.ps1` or `start_ecosystem.ps1`.
4. Build and launch the Electron client or generate electron-builder artifacts.

### Operational verification

Check `/health`, `/api/system/status`, `/api/agents`, `/metrics`, and `/ws/telemetry`. In the desktop, verify that mesh and ADK status indicators change only from live polling responses.

### Deployment limitations

The source snapshot does not confirm container images, Kubernetes manifests, reverse-proxy configuration, cloud secrets, or deployed release binaries. Windows packaging configuration exists, but installed artifact operation was not independently verified here.

---

## 15. Future Improvements

### Planned technical improvements

1. **Automated CI:** Run desktop, pytest, security, and build jobs on every change.
2. **Distributed audit deployment:** Establish replicated MongoDB or a signed external ledger for cross-host provenance.
3. **Production identity automation:** Add managed SPIFFE/SPIRE lifecycle and certificate renewal controls.

### Architecture improvements

The system would benefit from a deployment profile that clearly separates development, staging, and production policies, plus health-check and migration tooling for database state.

### Feature improvements

Potential additions include end-user authentication, role-based desktop authorization, mobile response support, additional SIEM exporters, and browser-independent administration.

### Testing improvements

Add live integration tests for provider credentials, Electron packaging, WebSocket reconnect, MongoDB failover, strict SPIFFE mode, and end-to-end tool interception.

### Security improvements

Practical improvements include regular dependency audits, secret scanning, certificate rotation, stronger sandbox resource controls, explicit key rotation, and deployment-specific CSP and CORS lockdown.

### Lessons Learned

This research and academic project demonstrates that a complete agent security implementation requires system integration across cryptography, policy, backend services, user interfaces, and tests. Local setup is easier when service startup, environment variables, and health endpoints are explicit. It also shows that honest degradation is important: a professional interface should report unavailable or unverified state rather than manufacturing operational results.

The remaining limitation is that many security guarantees are only as strong as their deployment configuration. Architecture and tests establish the design, but cloud infrastructure, live providers, and distributed persistence need independent operational verification.

---

## 16. Skills Demonstrated

### Technical skills

| Skill | Application in this project | Evidence |
|---|---|---|
| Python backend engineering | FastAPI mesh and agent runtime | `walmerklx_system/Mesh/src/`, `ADK_Playground/` |
| Electron and React | Context-isolated desktop console | `SOFTWARES/WalmerklxClient/` |
| Cryptographic identity | Certificates, capabilities and DAG records | `Mesh/src/mesh/`, `certs/`, `audit/` |
| Security policy | DLP, guardrails, DIFC and SOAR | `Mesh/src/security/`, `opaf/`, `soar/` |
| Test engineering | pytest and Node contract verification | Mesh tests and `test/contracts.test.js` |

### Engineering skills

- Service orchestration and Windows process lifecycle management.
- API and WebSocket integration across independent Python and Electron processes.
- Local persistence and optional database adapter design.
- Security-focused code organization and degradation-state handling.
- Technical documentation and academic deliverable preparation.

### Problem-solving

The project solves the problem of securing autonomous agents by composing independent enforcement modules and exposing a local desktop observability surface. It also separates authoritative live state from UI presentation, reducing the risk of fabricated dashboards.

### Practical development experience

The repository demonstrates desktop packaging, backend startup scripts, environment setup, policy configuration, test organization, and research asset generation. No claimed production deployment is substituted for source and local verification evidence.

---

## 17. Author Profile

### Project author

**TheOrionGD**

The repository metadata identifies TheOrionGD as the project author and maintainer. The source includes the desktop package author field and MIT copyright declaration for the maintainer.

### Profiles

- GitHub: [https://github.com/TheOrionGD](https://github.com/TheOrionGD)
- LinkedIn: [https://www.linkedin.com/in/theoriongd/](https://www.linkedin.com/in/theoriongd/)

### Project contribution

The verified contribution represented by the repository is the Walmerklx system integration: Python mesh and agent services, Electron desktop console, security modules, tests, documentation, and research deliverables.

### Repository contributors

No additional contributor list is available in the repository snapshot. GitHub should be consulted for a definitive contributor history.

---

## 18. License and Acknowledgements

### License

This project is distributed under the **MIT License**.

See the [LICENSE](LICENSE) file for complete licensing terms.

### Third-party acknowledgements

| Resource | Purpose | Attribution or license |
|---|---|---|
| FastAPI / Uvicorn / Pydantic | Python API runtime | Third-party open-source dependencies |
| Google ADK | Multi-agent runtime | Third-party open-source SDK |
| React / Electron / Vite | Desktop UI and runtime | Third-party open-source dependencies |
| Lucide React | Interface icons | Third-party open-source dependency |
| PyMongo / MongoDB | Optional provenance storage | Third-party database technology |
| wasmtime | WebAssembly sandbox runtime | Third-party open-source dependency |
| SPIFFE / cryptography | Workload identity and cryptographic operations | Third-party open-source libraries |

### Assets and references

The repository includes project diagrams and research figures in `figures/`, `DELIVERABLES/`, and `walmerklx_system/ADK_Playground/docs/`. The project also includes academic deliverables and comparison documents under `DELIVERABLES/`.

### Final note

Walmerklx is an implemented research and local prototype for cryptographic agent security. Its code and tests demonstrate a substantial defense-in-depth architecture, while live inference, distributed persistence, strict production identity, and hosted deployment remain configuration-dependent.

---

<p align="center">
  <sub>Powered by Python, FastAPI, Google ADK, React, Electron, and TypeScript Â· Developed and maintained by <a href="https://github.com/TheOrionGD">TheOrionGD</a></sub>
</p>

<p align="center">
  <sub>Part of TheOrionGD Product Line Â· Walmerklx</sub>
</p>

---

## Academic Course Context

This project was built for the following academic course/milestone:

| Field | Details |
|---|---|
| **Semester** | Final Year |
| **Course Code** | `Capstone` |
| **Course Name** | Final Year Project |
| **Credits** | N/A |
| **Result / Status** | Completed |

---

## 19. Academic Course Mapping

This project was developed as part of the academic coursework undertaken during the Bachelor of Engineering in Computer Science and Engineering.

| Academic Detail | Information |
|---|---|
| Semester | SEM-7 |
| Course Code | CSB1411 |
| Course Name | Project Phase I |
| Project Directory | Walmerklx |

### Academic Context

Walmerklx represents **Project Phase I (`CSB1411`)**, delivering a multi-component zero-trust security and governance framework for autonomous AI agent swarmsâ€”combining a FastAPI security sidecar, Google ADK 8-domain swarm playground, X.509/SPIFFE identity, Wasmtime sandboxing, Merkle-DAG audit logging, and an Electron/React desktop console.

### Concepts Applied

- Zero-Trust Workload Identity & Authorization (X.509/SPIFFE identity and scoped capability validation)
- Decentralized Information-Flow Control & Sandboxing (DIFC policy evaluation, DLP/prompt guardrails, and Wasmtime sandboxing)
- Tamper-Evident Auditability (Merkle-DAG hashed audit ledger persisted in SQLite and optional MongoDB)
