# Security Policy — Worldekov Ecosphere

## Supported versions

The repository contains historical tags, but no security-support matrix or supported-version policy is published. Do not assume any tag or hosted endpoint is currently maintained or secure.

## Security architecture in source

- Spring Security uses a stateless filter chain and JWT-related token parsing.
- Most Spring API routes require authentication; selected endpoints are public, and method-level role checks are not uniformly applied.
- Next.js middleware checks selected page routes but explicitly skips `/api`; API handlers need individual authorization.
- FastAPI uses an `X-Internal-Service-Key` dependency for most routers; health and substation routes are outside that protected group.
- MongoDB access is implemented in selected client and Spring paths.

These are source-level controls, not evidence that the system is safe for production.

## Known security limitations

- The current client sign-in flow does not verify the submitted password; the Spring login path also creates or retrieves users without password verification.
- OTP delivery/verification implementations differ; the Spring service logs generated OTPs.
- Some role/tenant restrictions are selective or absent; client route protection cannot replace backend authorization.
- Example/default credentials and signing/service values exist in source/configuration. Do not reuse them; remove defaults and rotate any credentials that may have been used.
- CORS and provider fallback behavior require production review.
- The client database seed route resets collections by default and exposes GET and POST handlers.
- Some routes have fallback or simulated outputs, which can be mistaken for real data.
- No complete security test suite, dependency scanning workflow, or production threat model was found.

Do not use the current code for real accounts, sensitive data, or externally accessible production services without remediation and independent review.

## Secret management

- Supply credentials through private local/deployment environment configuration.
- Do not commit populated environment files, private keys, tokens, database URIs, certificates, or OTPs.
- Keep secret values out of logs, issues, pull requests, screenshots, and sample requests.
- Use least-privilege credentials and rotate values after accidental exposure.
- See [.env.example](.env.example) for variable names only; verify service-specific property binding before use.

## Reporting a vulnerability

Do not open a public issue with exploit details, credentials, or personal data. Use GitHub's private vulnerability reporting for this repository if it is enabled. If it is unavailable, contact the repository maintainer through the [GitHub profile](https://github.com/TheOrionGD) to request a private reporting channel, and disclose only the minimum information needed initially.

The repository does not publish a dedicated security email, supported-version matrix, response SLA, or formal remediation schedule. The maintainers should acknowledge privately, assess impact, coordinate a fix, and agree on disclosure timing with the reporter. Do not test against systems or data you do not own or have permission to assess.

## Dependency and configuration considerations

Review Node, Maven, Python, Android, and Electron dependencies before release. Python endpoint code imports `pandas` and `numpy`, which are not directly declared in the current Python manifests. Replace insecure defaults, restrict CORS and API access, validate uploaded files and request bodies, and verify database tenant boundaries.

Related documentation: [API_DOCUMENTATION.md](API_DOCUMENTATION.md), [ARCHITECTURE.md](ARCHITECTURE.md), and [CONTRIBUTING.md](CONTRIBUTING.md).
