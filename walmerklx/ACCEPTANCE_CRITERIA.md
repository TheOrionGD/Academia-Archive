# Acceptance Criteria — Walmerklx

> Verification evidence: [TASK.md](TASK.md), [API_DOCUMENTATION.md](API_DOCUMENTATION.md), [TECH_STACK.md](TECH_STACK.md), and [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md).

## AC-01 — Local dependency setup

- **Preconditions:** Windows; Python 3.11–3.13; Node/npm; repository checkout.
- **Positive:** The Python virtual environment and npm dependencies install.
- **Negative:** Unsupported Python or missing Node tools report explicit setup failures.
- **Expected:** Mesh/ADK imports and desktop build dependencies are available.
- **Status:** Source-configured; runtime unverified.

## AC-02 — Mesh health

- Start the mesh on port 8002.
- `GET /health` returns a health JSON response.
- `GET /api/system/status` returns status, DAG integrity and quarantine fields.
- Backend failure must produce desktop unavailable/disconnected state.
- **Status:** Implemented; live runtime unverified.

## AC-03 — ADK registry

- `GET /api/agents` returns eight swarms.
- Subagent registry counts total 80.
- Unknown agent ID on `/api/run` returns HTTP 404.
- **Status:** Implemented in source; live runtime unverified.

## AC-04 — Protected interception

- Required `AgentRequest` fields are validated.
- Identity/capability/policy/DLP/guardrail/budget/loop checks execute.
- The response indicates allow or deny and available decision fields.
- Invalid payloads return validation errors.
- **Status:** Implemented; live runtime unverified.

## AC-05 — Capability lifecycle

- Issue capability returns a signed capability or structured error.
- Verify/revoke operations use the source capability implementation.
- Revocation is represented in SQLite revocation state.
- **Status:** Implemented; live lifecycle unverified.

## AC-06 — DIFC and tool policy

- `/api/policy/tool-registry` exposes registered tools.
- `/api/policy/evaluate` evaluates source request fields.
- Denied information flow produces a deny/forbidden result.
- **Status:** Implemented.

## AC-07 — Provenance and DAG

- Audit events create parent-linked records.
- `/dag/verify` reports integrity and counts.
- `/api/dag/merkle-proof/{node_id}` returns a proof or explicit error.
- The UI does not invent audit data.
- **Status:** Implemented modules; live database verification unverified.

## AC-08 — SOAR containment

- Quarantine changes quarantine state in the backend.
- Release changes the workload state.
- `/api/soar/quarantined` exposes actual state.
- Missing backend results use explicit degradation state.
- **Status:** Implemented.

## AC-09 — Desktop security posture

- Electron context isolation is enabled.
- Renderer Node integration is disabled.
- The preload exposes only the typed bridge.
- External navigation/window creation is restricted.
- CSP is registered.
- **Verification:** `SOFTWARES/WalmerklxClient/test/contracts.test.js`.
- **Status:** Source/configuration verified.

## AC-10 — Desktop build and test

- `npm test` executes the Node contract suite.
- `npm run build` compiles Electron and renderer sources.
- `npm run dist:all` may create Windows packaging outputs.
- **Status:** Configured; not executed in this documentation review.

## AC-11 — Python testing

- Mesh pytest modules execute in a compatible environment.
- `python walmerklx_system/scripts/verify_system.py` executes source verification.
- ADK pytest modules execute where dependencies permit.
- **Status:** Configured; pass status unverified without execution.

## AC-12 — Environment separation

- `.env.example` contains placeholders only.
- Real credentials are never committed.
- MongoDB and SPIFFE remain optional unless configured.
- **Status:** Template hygiene source-configured.
