# Security Policy - UNIMESHZK

## Supported versions

The repository does not publish a formal support/version matrix. The mobile, backend, and landing-page package manifests report active development versions. A fix target should be agreed with maintainers before disclosure.

Related: [README](README.md), [Architecture](ARCHITECTURE.md), [Environment](.env.example), [API Documentation](API_DOCUMENTATION.md).

## Security architecture overview

- Firebase ID-token authentication is used for device registration.
- Device-session JWT bearer authentication is used by protected REST routes.
- Ed25519 key support exists for signing and device verification.
- Short-lived trust capsules are used for episode authorization.
- Zod validates environment and selected payloads.
- A hash-chained audit ledger records lifecycle events.
- HTTP CORS and global Fastify rate limiting are configured.

These controls are source-verified where noted, not equivalent to an independent security audit.

## Implemented controls

| Control | Status |
|---|---|
| Firebase bearer verification | Implemented source; credentials required |
| Device-session JWT verification | Implemented source |
| 64-character device fingerprint validation | Implemented |
| Device challenge TTL/single use | Implemented |
| Capsule expiry/revoke/redeem state | Implemented |
| Global 100-request/minute Fastify limit | Implemented |
| Central Fastify error handler | Implemented |
| Hash-chained audit log | Implemented |
| Secure keychain/keystore mobile access | Implemented source; platform verification required |

## Secret management

- Copy [.env.example](.env.example) to a local environment file.
- Never commit real MongoDB URLs, Firebase JSON, signing keys, TURN secrets, Brevo keys, or OTP credentials.
- Production signing keys and Firebase service-account JSON must be supplied through a secret manager or protected deployment environment.
- Mobile Firebase public configuration is not a substitute for service-account security.
- Local development may generate signing keys in development mode, but production startup requires configured key pairs.

## Reporting a vulnerability

Do not publicly disclose a vulnerability or exploit details before maintainers respond.

Use GitHub:

- Preferred: repository Private Vulnerability Reporting/Security Advisories if enabled for the project.
- If unavailable: open a GitHub issue that contains only a high-level summary and state how you can be contacted privately, or use the repository maintainer account to request a private channel.

Do not include credentials, private keys, personal data, or a working exploit in the initial public report.

## Responsible disclosure expectations

Include:
- Affected component and version/commit.
- Reproduction steps and prerequisites.
- Impact assessment.
- Suggested mitigation if available.
- Whether the issue has already been disclosed elsewhere.

The maintainer should acknowledge the report, investigate severity and impact, coordinate a fix window, and credit the reporter only if requested.

## Response process

1. Triage and confirm the report.
2. Reproduce in an isolated environment.
3. Assess affected deployments and data.
4. Prepare and test a fix.
5. Coordinate release and user guidance.
6. Publish an advisory or changelog entry after the fix, with minimal necessary technical detail.

No response SLA is declared in the repository.

## Dependency and configuration considerations

- Run backend/mobile lint and test suites.
- Audit npm dependencies and native dependency patches.
- Review MongoDB, Firebase, TURN, Brevo, CORS, and rate-limit configuration.
- Restrict `/api/admin/*` simulation and wipe endpoints outside controlled environments.
- Add a separate administrator role/authorization model before exposing admin operations.
- Review OTP process-memory storage and move to distributed storage if multi-instance deployment is added.
- Restrict CORS in production instead of relying on the source's `origin: '*'`.

## Known security limitations

- No independent security audit is included.
- Admin routes only require a device JWT; they do not verify an admin role.
- OTP state is in-memory and process-local.
- Watchdog and Socket.IO state are process-local.
- Global rate limits are not distributed.
- Firebase and external provider credentials are deployment prerequisites.
- Privacy guarantees for spatial matching require a reviewed threat model and field testing.
