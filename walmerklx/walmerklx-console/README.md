# Walmerklx — Cryptographic Security Framework for AI Agents

Desktop Control Panel (Electron + React + TypeScript).

---

## 1. System Architecture & Role

The **Walmerklx Desktop Client** serves as the authoritative desktop management and visualization layer for the underlying Walmerklx Zero-Trust security mesh backend (`walmerklx_system`).

```
[ Electron Renderer: React 19 + TypeScript + Vite ]
                       │
                       │ (Context-Isolated Bridge: window.walmerklxAPI)
                       ▼
[ Electron Preload: Strictly Typed IPC Whitelist ]
                       │
                       │ (ipcRenderer.invoke / ipcMain.handle)
                       ▼
[ Electron Main Process: Hardened Runtime + CSP ]
        │                                  │
        ▼ (Port 8002)                      ▼ (Port 8000)
[ Mesh Sidecar Proxy ]              [ ADK Playground Server ]
  • 12-Stage Zero-Trust Pipeline      • 8 Swarms / 80 Subagents
  • mTLS & SPIFFE PKI Attestation     • Interactive Run Execution
  • OPA Rego DIFC Lattice             • Multi-Agent Workflows
  • Bayesian Trust Engine & SIEM
  • SHA3-256 Merkle DAG Ledger
  • Real-Time WebSocket Telemetry
```

---

## 2. Implemented Screens & Feature Verification (14 Interactive Routes)

| # | Route / Screen | Description | Backend Source of Truth | Status |
|:---:|:---|:---|:---|:---:|
| 0 | **Setup Wizard** (`setup`) | Standalone initializer and configuration engine. Verifies workspace root, SPIFFE trust domain, OPA DIFC posture, and hardware readiness. | `window.walmerklxAPI.isSetupMode`, `app:finishSetup` | **VERIFIED** |
| 1 | **System Overview** (`overview`) | Operational health, 16 core security engines grid, real-time WebSocket telemetry console (`ws://127.0.0.1:8002/ws/telemetry`). | `GET /health`, `GET /api/system/status` | **VERIFIED** |
| 2 | **Agent Registry** (`agents`) | Searchable catalog of all 8 multi-agent swarms and 80 subagents; subagent inspection drawer with nominal baselines. | `GET /api/agents`, `GET /api/mesh/swarms` | **VERIFIED** |
| 3 | **Agent Topology** (`topology`) | Interactive Canvas/SVG network graph with live force-directed layout, node drag-and-drop, and automatic Light/Dark theme color synchronization. | `GET /api/agents` | **VERIFIED** |
| 4 | **Connection Manager** (`connect`) | Authorize inter-agent channels; source/destination selector, DIFC tool clearance, real-time `/intercept` submission, Merkle DAG hash display. | `POST /intercept`, `GET /api/policy/tool-registry` | **VERIFIED** |
| 5 | **Security Policies** (`policies`) | OPA Rego DIFC lattice viewer, registered tools integrity/secrecy matrix, live interactive Policy Evaluator sandbox. | `GET /api/policy/tool-registry`, `POST /api/policy/evaluate` | **VERIFIED** |
| 6 | **Identity & Trust** (`identity`) | 92 X.509 certificates and SPIFFE DIDs, Bayesian trust distribution matrix, Beta distribution parameters ($\alpha, \beta$, mean, variance). | `GET /api/trust-matrix`, `GET /api/trust/{agent_id}` | **VERIFIED** |
| 7 | **Adversarial Attacks** (`attacks`) | 30-vector penetration testing suite (OWASP Top 10 for LLMs / MITRE ATLAS) testing live sidecar defenses with instant execution feedback. | `GET /api/attacks`, `POST /api/attacks/simulate` | **VERIFIED** |
| 8 | **Provenance Ledger** (`provenance`) | W3C PROV-O causal provenance graph, parent XOR chaining, cryptographic node tainting, and live lineage tracing. | `GET /api/provenance/blocks`, `POST /api/provenance/verify` | **VERIFIED** |
| 9 | **SOAR Incidents** (`soar`) | 5-tier progressive mitigation escalation ladder (`MONITOR` $\to$ `RESTRICT` $\to$ `ISOLATE` $\to$ `QUARANTINE` $\to$ `TERMINATE`), active quarantine registry, and release controls. | `GET /api/soar/quarantine`, `POST /api/soar/quarantine` | **VERIFIED** |
| 10 | **Configuration Center** (`config`) | Dynamic schema-driven forms with transactional confirmations (Token budget rate limits, SOAR quarantine, Capability issuance, DLP redaction). | `POST /api/mesh/token-budget/{id}`, `POST /api/soar/quarantine`, `POST /api/capability/issue` | **VERIFIED** |
| 11 | **Audit & Activity** (`audit`) | Cryptographic SHA3-256 Merkle DAG event ledger, parent link verification (`/dag/verify`), forensic traces, and OTel/CEF syslog export. | `GET /api/dag/events`, `GET /dag/verify`, `GET /api/flight-recorder/export` | **VERIFIED** |
| 12 | **System Diagnostics** (`diagnostics`) | Shadow agent ambient trap monitor, circuit breaker state monitor (`/api/mesh/circuit-breakers`), shadow agent discovery and clearance. | `GET /api/mesh/shadow-agents`, `GET /api/mesh/circuit-breakers` | **VERIFIED** |
| 13 | **Settings & Preferences** (`settings`) | Backend endpoint profiles (Mesh 8002, ADK 8000, WS 8002), latency diagnostics, capability matrix, and one-click **Theme Switcher** (Dark / Light). | Desktop Client Preferences | **VERIFIED** |

---

## 3. Liquid Glass Design System (Dual-Theme Engine)

WalmerklxClient implements a zero-compromise, ultra-premium **Liquid Glass Design System** with complete dual-theme support verified by automated contract tests (`test/contracts.test.js`):

### 🌙 Dark Theme (Default Operational Posture)
- **Viewport Background (`--color-bg`):** Deep Slate `#363851`
- **Glass Card Surface (`--color-surface`):** Layered Slate `#41445F`
- **Sidebar Background (`--color-sidebar-bg`):** Obsidian Navy `#2D3048`
- **Primary Typography (`--color-text`):** High-Contrast Off-White `#EEF0F7`
- **Secondary Typography (`--color-text-muted`):** Muted Silver `#A0ACC0`
- **Primary Brand (`--color-primary`):** Muted Silver `#A0ACC0` (Hover: `#B8C2D2`)
- **Security Alarm Accent (`--color-accent`):** Crimson Red `#FB2B4A` (Hover: `#FF4560`)
- **Borders & Dividers (`--color-border`):** Steel Blue `#657691`

### ☀️ Light Theme (Ergonomic High-Legibility Posture)
- **Viewport Background (`--color-bg`):** Soft Lavender Ice `#EEF0F7`
- **Glass Card Surface (`--color-surface`):** Crisp Pure White `#FFFFFF`
- **Sidebar Background (`--color-sidebar-bg`):** Crisp Pure White `#FFFFFF`
- **Primary Typography (`--color-text`):** High-Contrast Deep Slate `#363851`
- **Secondary Typography (`--color-text-muted`):** Cool Steel Blue `#657691`
- **Primary Brand (`--color-primary`):** Cool Steel Blue `#657691` (Hover: `#52647D`)
- **Security Alarm Accent (`--color-accent`):** Crimson Red `#FB2B4A` (Hover: `#E51F3D`)
- **Borders & Dividers (`--color-border`):** Soft Mist Border `#DFE2E9`

### Dynamic Canvas Synchronization
The interactive Agent Topology canvas dynamically queries active computed CSS custom properties on theme switch. Graph background grids, swarm cluster boundaries, node body fills, text typography, and communication edges seamlessly transition between dark obsidian styling and crisp, high-contrast light styling in real time.

---

## 4. Discovered Capability Matrix

| Capability | Category | Supported | Backend Source of Truth |
|:---|:---:|:---:|:---|
| **mTLS & SPIFFE Workload PKI** | IDENTITY | **YES** | `Mesh/src/mesh/cert_manager.py`, `certs/` (92 certs) |
| **Ed25519 Capability Tokens** | IDENTITY | **YES** | `Mesh/src/mesh/capability.py` |
| **Zero-Knowledge Delegation (BN254)** | IDENTITY | **YES** | `Mesh/src/mesh/delegation.py` |
| **OPA Rego DIFC Security Lattice** | POLICY | **YES** | `Mesh/policies/difc_lattice.rego` |
| **DIFC Tool Security Registry** | POLICY | **YES** | `Mesh/policies/tool_registry.json` |
| **Token-Bucket Budget & Limiter** | GATEWAY | **YES** | `Mesh/src/gateway/token_limiter.py` |
| **Inter-Agent Circuit Breaker** | GATEWAY | **YES** | `Mesh/src/gateway/circuit_breaker.py` |
| **DLP & Secret Scrubber** | GATEWAY | **YES** | `Mesh/src/security/dlp.py` |
| **Zero Ambient Authority Shadow Trap** | GATEWAY | **YES** | `Mesh/src/mesh/shadow_discovery.py` |
| **Automated SOAR Blast-Radius Isolation** | SOAR | **YES** | `Mesh/src/soar/response.py` |
| **SHA3-256 Merkle DAG Ledger** | AUDIT | **YES** | `Mesh/src/audit/dag_logger.py` |
| **Real-Time WebSocket Telemetry** | TELEMETRY | **YES** | `Mesh/src/main.py:ws_telemetry` |

---

## 5. Strict Data Integrity & Governance Rules

In compliance with `SOFTWARES/rules.json`:
1. **Zero Fake Data:** Mock, dummy, or fabricated security events, fake agents, synthetic scores, or artificial success messages are prohibited.
2. **Honest Degradation States:** When live data is unreachable or empty, the UI displays explicit standard degradation states:
   - `EMPTY`: Valid query completed with zero records.
   - `UNAVAILABLE`: Target backend service is offline.
   - `STALE`: Out-of-date cache with explicit timestamp disclaimer.
   - `DISCONNECTED`: Backend transport connection closed.
   - `UNVERIFIED`: Data received without verified cryptographic signature from the Root CA.

---

## 6. Development, Build & Verification Commands

### Run Automated Contract Tests (11/11 Passing)
```powershell
npm test
```
*Validates theme token integrity (Dark & Light tokens), IPC channel whitelist, rules.json non-fabrication adherence, and Electron security settings.*

### Build Production Bundles
```powershell
# Build both Vite renderer bundle and TypeScript Electron main/preload
npm run build

# Or individually:
npm run build:renderer
npm run build:electron
```

### Launch Desktop Application
```powershell
npm run desktop
```

### Launch Development Server with Hot-Reload
```powershell
npm run dev
```

---

## 6. Source Repository

- **GitHub Repository:** [https://github.com/TheOrionGD/Academia-Archive.git](https://github.com/TheOrionGD/Academia-Archive.git)

---

## 7. Private/Local Windows Release & Code Signing

- This Windows Electron release (`Walmerklx`, App ID `com.theoriongd.walmerklx`, Publisher `TheOrionGD`) is a **private/local release** signed with a **self-signed Authenticode certificate** (`SHA-256`, RSA 4096).
- The certificate and its password are stored locally outside Git (`certs/local-prod/windows/theoriongd-walmerklx.pfx` and root `.env` via `WIN_CSC_LINK` / `WIN_CSC_KEY_PASSWORD`) and must never be committed.
- `TheOrionGD` is trusted **only on machines where the local certificate is explicitly installed** (for example, in the current user's Trusted People store).
- On machines without the local certificate installed, Windows may display an **Unknown Publisher** or **Microsoft Defender SmartScreen** warning.
- Standard Windows Authenticode policy (`signtool verify /pa /v`) reports an untrusted root chain unless the certificate is trusted by a root authority.
- **This self-signed certificate is not a public-production trust certificate.** Public distribution requires a publicly trusted CA-issued code signing certificate (or trusted cloud signing service).
- Do not disable Windows security controls or bypass SmartScreen warnings.

