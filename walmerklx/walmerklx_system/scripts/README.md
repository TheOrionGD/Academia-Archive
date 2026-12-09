# Walmerklx Enterprise Operations & Automation Scripts

Comprehensive automation, benchmarking, testing, and telemetry toolchain for the Walmerklx Zero-Trust Multi-Agent System (MAS).

---

## 🛠️ Script Inventory & Architecture

| Script | Purpose | Key Subsystems Interfaced |
|---|---|---|
| [`attack_runner.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/scripts/attack_runner.py) | Executes the full 30-scenario benchmark suite (`CTL-001` + `ATK-001`..`ATK-029`). Generates comparative CSVs and markdown reports. | `attacks`, `experiments`, `Mesh` |
| [`build_wasm_modules.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/scripts/build_wasm_modules.py) | Compiles `.wat` text definitions to `.wasm` binaries (`data_filter`, `benign_math`, `infinite_loop`) and validates sandboxed execution. | `Mesh/wasm_modules`, `Mesh/src/wasm_sandbox` |
| [`export_telemetry.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/scripts/export_telemetry.py) | Verifies causal DAG hash integrity and exports audit logs to ArcSight CEF, OpenTelemetry JSON, and forensic CSV. | `Mesh/src/audit`, `Mesh/walmerklx_audit.db` |
| [`generate_all_agent_certs.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/scripts/generate_all_agent_certs.py) | Generates and cryptographically signs X.509 PKI workload identities across all 8 swarms (80 subagents + 3 infra nodes, 92 identities total). | `certs/`, `certs/registry.json` |
| [`generate_dataset.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/scripts/generate_dataset.py) | Generates evaluation datasets: 30 benchmark attacks + 400 synthetic multi-domain evaluation prompts (200 benign, 200 adversarial). | `DELIVERABLES/`, `attacks` |
| [`simulate_swarm_traffic.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/scripts/simulate_swarm_traffic.py) | Real-time concurrent traffic simulator across all 8 swarms with optional adversarial injection, rate limiting, and circuit breakers. | `ADK_Playground`, `Mesh/src/gateway`, `Mesh/src/security` |
| [`verify_system.py`](file:///o:/PROJECTS/Walmerklx/walmerklx_system/scripts/verify_system.py) | Master end-to-end regression & health check verifying all 6 subsystems (PKI, Swarms, Mesh, Wasm, DAG, Attacks). | All subsystems |

---

## 🚀 Usage & Runbooks

### 1. Master System Verification
Runs 38 automated assertions across PKI, Swarm topologies, Zero-Trust Gateway, WebAssembly sandbox, Causal DAG tamper-evidence, and 30-attack definitions.
```powershell
& ".\ADK_Playground\.venv\Scripts\python.exe" scripts/verify_system.py
```
Options:
- `--verbose`, `-v`: Print detailed diagnostic logs.
- `--fail-fast`: Terminate immediately on first subsystem error.

---

### 2. Full 30-Attack Benchmark Suite
Executes Scenario A (Unprotected baseline) vs Scenario B (Walmerklx Zero-Trust Mesh Sidecar) across all 30 MAS attack vectors:
```powershell
& ".\ADK_Playground\.venv\Scripts\python.exe" scripts/attack_runner.py --trials 1
```
Artifacts generated:
- `experiments/results/scenario_a.json`
- `experiments/results/scenario_b.json`
- `experiments/results/comparison.csv`
- `docs/benchmark-report.md`

---

### 3. Concurrent Swarm Traffic Simulator
Simulates high-throughput inter-agent transactions across all 8 swarms with realistic domain payloads (Finance, Medical, DevSecOps, Smart City, Cyber Defense, Legal, E-Commerce, Trifecta) and adversarial injection:
```powershell
& ".\ADK_Playground\.venv\Scripts\python.exe" scripts/simulate_swarm_traffic.py --requests 50 --concurrency 5 --adversarial-ratio 0.20
```
Options:
- `--requests`, `-n`: Total transactions to generate (default: 50).
- `--concurrency`, `-c`: Number of worker threads (default: 5).
- `--adversarial-ratio`, `-a`: Ratio of adversarial attack injection (default: 0.20 = 20%).
- `--output-report`, `-o`: Output JSON file for detailed per-transaction telemetry.

---

### 4. SIEM & Observability Telemetry Exporter
Extracts immutable causal DAG audit events from `walmerklx_audit.db`, validates SHA3-256 hash chains, and exports to enterprise SIEM formats:
```powershell
& ".\ADK_Playground\.venv\Scripts\python.exe" scripts/export_telemetry.py --format all --verify-integrity
```
Formats generated in `DELIVERABLES/telemetry_exports/`:
- **ArcSight CEF** (`.cef`): Ready for Splunk, HP ArcSight, IBM QRadar, Microsoft Sentinel.
- **OpenTelemetry LogRecord v1** (`_otel.json`): Ready for Datadog, Elastic, Grafana Loki.
- **Forensic Audit CSV** (`.csv`): Tabular export with parent XOR hashes for compliance auditors.

---

### 5. WebAssembly Toolchain Builder
Compiles WAT source files to binary WASM and executes live sandbox validation tests:
```powershell
& ".\ADK_Playground\.venv\Scripts\python.exe" scripts/build_wasm_modules.py --force
```
Managed modules in `Mesh/wasm_modules/`:
- `data_filter.wasm`: Zero-trust token and bitwise filtering module.
- `benign_math.wasm`: Arithmetic and fibonacci test workload.
- `infinite_loop.wasm`: Epoch timeout interruption validation test.

---

### 6. PKI Workload Certificate Generator
Issues 64 X.509 certificates and private keys across all swarms and infrastructure nodes, updating `certs/registry.json`:
```powershell
& ".\ADK_Playground\.venv\Scripts\python.exe" scripts/generate_all_agent_certs.py
```

---

### 7. Evaluation Dataset Generator
Generates reproducible synthetic benchmarking prompts and MITRE ATLAS aligned scenarios:
```powershell
& ".\ADK_Playground\.venv\Scripts\python.exe" scripts/generate_dataset.py
```
Output deliverables:
- `DELIVERABLES/evaluation_dataset.json` (176 KB)
- `DELIVERABLES/evaluation_dataset.txt` (27 KB)
