# Walmerklx

Zero-trust security framework, multi-agent playground, and Electron desktop console for autonomous AI agent swarms.

## Canonical Repository Layout

```text
walmerklx/
├── walmerklx-gateway/             # :8100 Edge API Gateway, proxy/, rate limiter & circuit breaker
├── walmerklx-identity/            # :8101 Identity, SPIFFE/DID, capabilities, delegation, circuits
├── walmerklx-policy/              # :8102 Policy, OPA/DIFC rules, decision engine & risk model
├── walmerklx-agent-orchestrator/  # :8103 Swarm orchestrator, playground_server.py, agents/, tests/
├── walmerklx-tool-gateway/        # :8104 Tool Gateway, MCP server/gateway, WASM sandbox & modules
├── walmerklx-model-gateway/       # :8105 Model Gateway, DLP scrubbing & prompt guardrails
├── walmerklx-audit/               # :8106 Audit DAG, provenance ledger & db_utils
├── walmerklx-telemetry/           # :8107 Telemetry ingestion, SIEM & swarm baselines
├── walmerklx-admin-api/           # :8108 Admin control plane & SOAR orchestration
├── walmerklx-console/             # :8109 Electron + React operator console (NOT a security boundary)
├── walmerklx_platform/            # Shared auth boundary, service registry, runtime & architecture tests
├── config/                        # Separated environment templates (dev / staging / prod)
├── deploy/                        # docker-compose.yml & Kubernetes zero-trust NetworkPolicies
├── docs/                          # Architecture, API contracts, specs, and research docs
├── scripts/                       # Release automation, local bootstrap & release-gate checks
├── rules.json                     # Governance & data-integrity contract specification
├── start.ps1                      # Supported local startup script
├── package.json                   # Root build, test, lint, start, and release commands
├── VERSION                        # Single source of truth for current SemVer version
├── CHANGELOG.md                   # Release history
├── .python-version                # Recommended Python version
└── .nvmrc                         # Recommended Node.js version
```

## Canonical Service Ports & Health Checks

| Service | Default Port | Liveness | Readiness |
| :--- | :---: | :--- | :--- |
| **walmerklx-gateway** | `8100` | `GET /health` | `GET /ready` |
| **walmerklx-identity** | `8101` | `GET /health` | `GET /ready` |
| **walmerklx-policy** | `8102` | `GET /health` | `GET /ready` |
| **walmerklx-agent-orchestrator** | `8103` | `GET /health` | `GET /ready` |
| **walmerklx-tool-gateway** | `8104` | `GET /health` | `GET /ready` |
| **walmerklx-model-gateway** | `8105` | `GET /health` | `GET /ready` |
| **walmerklx-audit** | `8106` | `GET /health` | `GET /ready` |
| **walmerklx-telemetry** | `8107` | `GET /health` | `GET /ready` |
| **walmerklx-admin-api** | `8108` | `GET /health` | `GET /ready` |
| **walmerklx-console** | `8109` | `GET /health` | — |

Staging and production require fail-closed configuration (no `MOCK_LLM`, no wildcard CORS, no development credentials, live `SPIFFE_ENDPOINT_SOCKET`, and live LLM API key) and launch via `deploy/docker-compose.yml`.

## Supported Runtime Matrix

| Runtime | Supported Versions | Recommended | Source |
| :--- | :--- | :--- | :--- |
| **Python** | `3.11`, `3.12`, `3.13` (`>=3.11,<3.14`) | `3.12` (`.python-version`) | `walmerklx-agent-orchestrator/pyproject.toml` |
| **Node.js** | `22 LTS`, `24 LTS`, `26` (`>=22.0.0 <27.0.0`) | `22` (`.nvmrc`) | `package.json`, `walmerklx-console/package.json` |

## Environment Configuration

The repository uses a **single global root-level `.env` file** (`./.env`, git-ignored) as the only active environment file across all services, scripts, Docker Compose overlays, and local tests.

- **Active file:** `.env` (loaded via `walmerklx_platform.common.walmerklx_env.load_root_env()` and `start.ps1`; pass `--env-file .env` to Docker Compose).
- **Profiles inside `.env`:** `WALMERKLX_ENV=local-production` with `WALMERKLX_PROD=0`, `MOCK_LLM=0`, and `SPIFFE_ENFORCE=true` selects local production. Changing `WALMERKLX_ENV` changes the runtime profile only when the required infrastructure exists.
- **Inactive archived templates:** Old templates (`config/development.env.example`, `config/staging.env.example`, `walmerklx-agent-orchestrator/.env.example`) are archived under `config/env-archive/` and are not loaded automatically. Cloud-production placeholder reference remains in `config/production.env.example`.

Never commit `.env` files, private keys, certificates, databases, or generated telemetry exports.

## Infrastructure Modes

| Tier | Infrastructure |
| :--- | :--- |
| **Local Docker infrastructure** | `deploy/docker-compose.infrastructure.yml` (PostgreSQL, Redis, Redpanda, OTel Collector; optional profiles `security`, `siem`) — all pinned by `@sha256` digest on internal networks. |
| **Local production** | `deploy/docker-compose.infrastructure.yml` + `deploy/docker-compose.local-prod.yml` overlay: hash-chained append-only Walmerklx audit ledger, local Vault Transit, local PostgreSQL, local Redis TLS (`rediss://`), local Redpanda, local SPIRE, local OpenSearch TLS (`https://`), local CA certificates (`certs/local-prod/`), local Kubernetes/Docker, and local Ed25519 artifact signing. Evaluated with `scripts/check_release_gates.py --profile local-production` (separate from cloud production and GA readiness). |
| **Staging external infrastructure** | Supabase PostgreSQL (`sslmode=verify-full`, RLS), TLS Redis (`rediss://`), TLS Kafka/Redpanda (`kafka+ssl://`), live LLM API key, SPIRE agent socket, Cloud KMS. |
| **Cloud production infrastructure** | Managed PostgreSQL (TLS/RLS/PITR), WORM object storage (S3 Object Lock / GCS Bucket Lock / Azure Immutable Blob), Redis (TLS), Kafka/NATS (TLS/mTLS), OpenSearch/SIEM (TLS), production SPIRE + KMS/HSM. Evaluated with `scripts/check_release_gates.py --strict-production`. |

### Startup Modes (`start.ps1`)

```powershell
.\start.ps1 -Mode Local          # Local Python services + console
.\start.ps1 -Mode Local -NoDesktop
.\start.ps1 -Mode Docker         # Local infra + 10-service Compose stack
.\start.ps1 -Mode Kubernetes     # Apply deploy/kubernetes manifests
.\start.ps1 -ValidateOnly        # Validate config without starting services
```

### Supabase PostgreSQL Migrations (Non-Destructive)

```powershell
psql "$env:WALMERKLX_DATABASE_URL" -v ON_ERROR_STOP=1 -f walmerklx_platform/data/migrations/001_initial_schema.sql
psql "$env:WALMERKLX_DATABASE_URL" -v ON_ERROR_STOP=1 -f walmerklx_platform/data/migrations/002_backup_dr_and_lifecycle.sql
# Or use the guarded helper:
.\scripts\apply_supabase_migrations.ps1 -DryRun
```

> **Note:** Supabase provides managed PostgreSQL, TLS, and RLS capability. Verify PITR/backups on your selected plan; KMS/HSM signing, WORM audit locking, SIEM retention, and independent pen-testing remain the operator's responsibility.

### Kubernetes (Docker Desktop / Kind)

```powershell
# Kind:
kind create cluster --name walmerklx-dev
kubectl apply -k deploy/kubernetes/
kubectl get pods -n walmerklx
```

### SPIRE Socket Note (Windows Docker Desktop)
Unix domain sockets inside Linux containers (`unix:///run/spire/sockets/agent.sock`) are shared between containers via a named Docker volume (`spire_agent_socket`). Direct host-side access from Windows processes requires WSL2/Linux or Kubernetes.

## Quickstart & Root Commands

```powershell
# 1. Install desktop dependencies
npm --prefix walmerklx-console install

# 2. Build the desktop application
npm run build

# 3. Run desktop contract tests & lint
npm test
npm run lint

# 4. Run Python service tests
npm run test:python

# 5. Start the full ecosystem (Mesh :8002 + ADK :8000 + Desktop UI)
npm start

# Start headless (Mesh :8002 + ADK :8000 only)
npm run start:headless
```

## Versioning & Changelog

Versions are synchronized across `VERSION`, `package.json`, `walmerklx-console/package.json`, and `walmerklx-agent-orchestrator/pyproject.toml`.

```powershell
npm run version:patch   # Bump patch version & prepend CHANGELOG.md
npm run version:minor   # Bump minor version & prepend CHANGELOG.md
npm run version:major   # Bump major version & prepend CHANGELOG.md
npm run changelog       # Refresh CHANGELOG.md from git history
```

## Additional Documentation

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md), [docs/SECURITY.md](docs/SECURITY.md), and [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md).
