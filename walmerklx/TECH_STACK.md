# Technology Stack — Walmerklx

> Single-source status and cross-references: [README.md](README.md), [ARCHITECTURE.md](ARCHITECTURE.md), [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md), and [API_DOCUMENTATION.md](API_DOCUMENTATION.md).

## 1. Programming languages

| Technology | Purpose | Status |
|---|---|---|
| Python | Mesh, ADK, policy, audit and tests | Implemented |
| TypeScript | Electron processes and React desktop source | Implemented |
| TSX/HTML/CSS | Desktop renderer and liquid-glass UI | Implemented |
| JavaScript | Desktop contract tests | Implemented |
| PowerShell/batch | Windows local orchestration | Implemented |
| Rego | DIFC policy | Implemented/configuration present |
| WebAssembly | Wasmtime sandbox support | Implemented module/configuration present |

## 2. Frontend and desktop

| Technology | Manifest value | Purpose |
|---|---|---|
| React | `^19.3.1` | Desktop UI components |
| React DOM | `^19.3.1` | Renderer mounting |
| Electron | `^45.0.0` | Desktop process host |
| TypeScript | `~6.0.3` | Strict desktop source |
| Vite | `^8.3.4` | Development/bundle tooling |
| `@vitejs/plugin-react` | `^6.1.2` | React transform |
| Lucide React | `^1.61.0` | Interface icons |
| clsx | `^2.1.1` | Conditional class composition |
| concurrently | `^10.0.6` | Combined desktop/Vite development |
| oxlint | `^1.88.0` | Lint runner |

## 3. Backend and runtime

| Technology | Source | Purpose |
|---|---|---|
| FastAPI | Mesh and ADK manifests/source | HTTP APIs and WebSocket telemetry |
| Uvicorn | Mesh and ADK runtime dependencies | ASGI server |
| Pydantic | Backend models | Request validation |
| Google ADK | `ADK_Playground/pyproject.toml` | Multi-agent runtime |
| Groq | ADK dependency | Optional live LLM provider |
| Google GenAI | ADK wrapper/provider configuration | Optional live Gemini inference |
| httpx | Mesh requirements | HTTP client support |
| sentence-transformers | Mesh requirements | Semantic drift/embedding support |
| SciPy | Mesh requirements | Supporting numerical operations |
| Presidio analyzer/anonymizer | ADK pyproject | PII processing support |

## 4. Database and persistence

- **SQLite:** Implemented local audit, decisions, trust, nonce, revocation and provenance storage.
- **MongoDB/PyMongo:** Optional provenance backend and optional ADK/identity integration.
- **MongoDB tooling:** `mongomock` is declared for ADK testing.
- **No Prisma/ORM migration system:** No `schema.prisma` or migration framework was found.

See [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md).

## 5. Authentication and identity

The repository implements or includes workload cryptography and identity modules:

- X.509 certificate management
- SPIFFE certificate management
- DIDs
- Capability issuance/delegation/revocation
- Replay nonce storage
- Optional SPIFFE fail-closed mode

A desktop end-user login provider, OAuth provider, JWT session service or role database is not implemented. The direct desktop UI therefore does not represent a user authentication system.

## 6. Security and AI libraries

- `cryptography` for certificate/capability cryptography
- `py_ecc`, `spiffe` and `pymongo` in the ADK manifest
- `wasmtime` in the Mesh requirements
- Presidio analyzer/anonymizer in the ADK manifest
- Rego policy files for DIFC
- Sentence-transformers for semantic drift

## 7. Build and packaging

Desktop scripts in [package.json](SOFTWARES/WalmerklxClient/package.json):

```powershell
npm run build
npm run dev
npm run desktop
npm run setup
npm run dist
npm run dist:all
npm test
npm run lint
```

electron-builder is configured for NSIS, portable, ZIP and unpacked Windows targets.

## 8. Infrastructure and deployment

- Windows PowerShell and batch launch scripts.
- Local ports 8002, 8000 and 5173.
- Electron packaging to `SOFTWARES/WalmerklxClient/release/` when built.
- No Docker, Kubernetes, Terraform or CI/CD workflow confirmed.
- No hosted cloud deployment manifest is verified.

## 9. Configured versus operationally verified integrations

| Integration | Status | Verification |
|---|---|---|
| FastAPI mesh | Implemented | Routes and tests present |
| Google ADK | Implemented | Registry/server source present |
| React/Electron | Implemented | Contract tests and build scripts present |
| SQLite | Implemented | Table definitions and tests present |
| MongoDB | Partially implemented/configuration-dependent | Adapter and tests present |
| Gemini/Groq | Configured as optional providers | Live operation requires credentials |
| SPIFFE/SPIRE | Configured/optional | Strict mode depends on external socket/configuration |
| Prometheus metrics | Implemented | `/metrics` route present |
| WebSocket telemetry | Implemented | `/ws/telemetry` route present |
| CI/CD | Not implemented/not detected | No workflow files detected |

## Node.js Manifest (`SOFTWARES/WalmerklxClient/package.json`)
### Scripts
- `npm run dev`: `vite`
- `npm run build:electron`: `tsc -p tsconfig.electron.json`
- `npm run build:renderer`: `vite build`
- `npm run build`: `tsc -p tsconfig.electron.json && vite build`
- `npm run start`: `tsc -p tsconfig.electron.json && electron dist-electron/main.js`
- `npm run desktop`: `tsc -p tsconfig.electron.json && electron dist-electron/main.js`
- `npm run setup`: `tsc -p tsconfig.electron.json && electron dist-electron/main.js --setup`
- `npm run dev:desktop`: `concurrently -k "vite" "npm run start"`
- `npm run dev:setup`: `concurrently -k "vite" "tsc -p tsconfig.electron.json && electron dist-electron/main.js --setup"`
- `npm run dist`: `npm run build && electron-builder`
- `npm run dist:all`: `npm run build && electron-builder --win nsis portable zip dir`
- `npm run dist:setup`: `npm run build && electron-builder --win nsis`
- `npm run dist:portable`: `npm run build && electron-builder --win portable`
- `npm run dist:zip`: `npm run build && electron-builder --win zip`
- `npm run dist:dir`: `npm run build && electron-builder --dir`
- `npm run test`: `node --test test/contracts.test.js`
- `npm run lint`: `oxlint`
- `npm run preview`: `vite preview`
### Dependencies
- `clsx`: `^2.1.1`
- `lucide-react`: `^1.61.0`
- `react`: `^19.3.1`
- `react-dom`: `^19.3.1`
### DevDependencies
- `@types/node`: `^24.19.2`
- `@types/react`: `^19.3.0`
- `@types/react-dom`: `^19.3.0`
- `@vitejs/plugin-react`: `^6.1.2`
- `concurrently`: `^10.0.6`
- `electron`: `^45.0.0`
- `electron-builder`: `^26.18.0`
- `oxlint`: `^1.88.0`
- `typescript`: `~6.0.3`
- `vite`: `^8.3.4`

## Python Requirements (`walmerklx_system/Mesh/requirements.txt`)
- `fastapi`
- `uvicorn[standard]`
- `pydantic`
- `cryptography`
- `httpx`
- `sentence-transformers`
- `scipy`
- `wasmtime`
- `pymongo`
- `pyspiffe`
- `websockets`
