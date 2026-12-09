# Security Policy

## Supported versions

The repository has no tagged releases or published support matrix. `package.json` identifies the project as version `0.0.0`. Security fixes should target the current default branch unless a maintainer defines another policy.

## Reporting a vulnerability

Do not publish secrets or exploit details in a public issue. A dedicated private security contact is not configured in the repository. Use a GitHub issue only for non-sensitive security concerns and avoid including credentials, API keys, database URIs, or personal data.

Report:

- Affected file or endpoint
- Reproduction steps
- Impact and prerequisites
- Suggested mitigation
- Relevant non-sensitive logs

## Security architecture

The frontend compares demo credentials locally and stores a numeric user ID in `localStorage`. The Express API is not protected by authentication middleware. Mongoose persists application entities, but user passwords are not hashed.

## Implemented controls

- Environment variables are used for MongoDB and Gemini configuration.
- `.gitignore` excludes `.env` and `.env.local`.
- MongoDB Atlas credentials are pulled from `MONGODB_URI` rather than embedded in server source.
- API JSON input has a 50 MB body limit.
- Gemini calls are isolated in frontend service modules.

## Known limitations

| Area | Current state |
|---|---|
| Authentication | Demo frontend username/password comparison |
| Authorization | No server-side role enforcement |
| Password storage | Plaintext in seed/demo user objects and Mongoose schema |
| CORS | Configured for all origins |
| Secrets | Gemini key is injected into frontend build code |
| Validation | Limited Mongoose and form validation |
| Rate limiting | Not implemented |
| CSRF/session protection | No server-issued session or CSRF mechanism |
| Encryption | No application-encryption implementation is verified |
| Audit logging | Request logging exists; security audit logging does not |

The login page's visual GDPR or AES claims are not evidence of implemented compliance or encryption controls.

## Secret management

Use [.env.example](.env.example) as the safe variable template. Never commit real Gemini keys or MongoDB credentials.

Frontend variables are embedded in Vite output according to `vite.config.ts`; a Gemini API key must therefore be treated as browser-visible.

## Dependency and configuration considerations

- No automated dependency audit or lockfile security workflow is configured.
- `package-lock.json` provides dependency resolution.
- No CI/CD security scan is present.
- MongoDB should use least-privilege credentials outside local development.
- CORS and mutation routes require hardening before production use.

## Recommended response process

1. Acknowledge and triage the report.
2. Confirm affected versions and prerequisites.
3. Remove or rotate exposed credentials immediately.
4. Implement and test a focused fix.
5. Update documentation and acceptance criteria.
6. Document the fix in [CHANGELOG.md](CHANGELOG.md).

## Data protection limitations

The repository does not implement server-side encryption, retention policies, backups, or account recovery. Browser `localStorage` stores user IDs and offline copies in plaintext-accessible browser storage.
