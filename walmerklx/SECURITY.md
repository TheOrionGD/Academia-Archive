# Security Policy — Walmerklx

> Technical context: [ARCHITECTURE.md](ARCHITECTURE.md), [API_DOCUMENTATION.md](API_DOCUMENTATION.md), [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md), and [TECH_STACK.md](TECH_STACK.md).

## 1. Supported versions

No formal release support table or deployed version matrix is maintained in the repository snapshot. Development is tracked through Git history rather than a published support policy.

## 2. Security architecture

Walmerklx implements or includes:

- X.509 certificate and workload identity handling.
- SPIFFE support with optional enforcement mode.
- Capability issuance/delegation/revocation and replay nonce storage.
- DIFC tool labels and OPA policy evaluation.
- DLP redaction and prompt guardrails.
- RPM/TPM/USD limits and circuit breakers.
- Bayesian trust and SOAR quarantine actions.
- SHA3-256 parent-linked audit/provenance state.
- Wasmtime execution sandbox modules.
- Context-isolated Electron with disabled renderer Node integration.

These controls are source-implemented and require correct deployment configuration before security claims apply.

## 3. Authentication and authorization

Mesh authorization combines workload identity, capabilities, policy, trust and SOAR state. The desktop is a local operator interface and does not implement end-user login or role-based account authorization.

External network exposure is not protected by a repository-defined user authentication scheme. Local bind/firewall placement and deployment authentication are operational responsibilities.

## 4. Secret management

- API keys belong in environment variables or ignored `.env` files.
- The repository templates contain placeholders or documented safe defaults.
- Private keys and certificates must not be committed.
- Electron code must not expose raw Node or IPC primitives to the renderer.

## 5. Vulnerability reporting

Do not publish exploitable details in a public issue before remediation coordination.

Use GitHub private vulnerability reporting for this repository if it is enabled. Otherwise, contact the maintainer through the verified [GitHub profile](https://github.com/TheOrionGD) and request a private disclosure channel. Include affected component, reproduction steps, impact, and logs with secrets removed.

## 6. Responsible disclosure expectations

- Do not access accounts or data outside the scope of the reported issue.
- Do not alter data or persistence stores beyond a minimal proof of impact.
- Do not reveal secrets or other people's credentials.
- Provide time for reproduction and remediation.

## 7. Response process

No published SLA or security-response timeframe is present. The maintainer should, as capacity allows:

1. Acknowledge the report.
2. Reproduce and determine affected components.
3. Assess exploitability and exposure.
4. Prepare and test a fix.
5. Publish an appropriate change/security note.
6. Coordinate public disclosure.

## 8. Dependency and configuration considerations

- MongoDB and SPIFFE require external operational validation.
- Live provider credentials require provider-side key controls.
- Python requirements include unpinned package entries.
- Electron packaging and CSP require build-time verification.
- No dependency vulnerability audit or SBOM output is confirmed.

## 9. Known limitations

- No independently certified benchmark or guarantee of containment against every attack.
- No hosted multi-tenant authentication.
- SQLite is local persistence, not distributed consensus.
- No confirmed CI security gate or container/Kubernetes hardening.
- Strict SPIFFE fail-closed behavior depends on external socket/configuration.
- No formal incident-response SLA or supported-release table is present.

## 10. Security-sensitive changes

Changes to identity, capability, policy, DLP, guardrails, Electron process boundaries, database lifecycle or SOAR should include focused tests and update [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md).
