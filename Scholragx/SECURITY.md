# Security Policy — Scholragx

## Supported versions

There are no tagged releases or release support matrix in the repository. Security fixes apply to the current default branch only unless maintainers state otherwise.

## Security architecture

The active API is open-access and uses `X-Session-ID` for application-level document scoping. It does not implement verified JWT login, account RBAC, or API-key middleware.

Security controls visible in source:

- CORS configuration.
- Pydantic/request validation on selected endpoints.
- Session filtering in document/chat/search routes.
- Secret values loaded from environment settings.
- Secret-bearing files are excluded by `.gitignore`.
- ChromaDB embedding-dimension validation.

## Secret management

- Copy `.env.example` to `backend/.env`.
- Never commit `.env`, provider keys, database credentials, or JWT/API tokens.
- Rotate any key found in source, logs, commits, or exported artifacts.
- Remove credentials from test scripts and reports.

## Authentication and authorization

No active user login or role enforcement was found. Do not represent public session isolation as authentication or RBAC. API-key CRUD creates records, but source inspection found no middleware that validates those records.

## Reporting vulnerabilities

Do not publish exploitable details in public issues.

Report suspected vulnerabilities privately through the repository owner:

- [TheOrionGD on GitHub](https://github.com/TheOrionGD)

Include:

- Affected path/component.
- Reproduction steps.
- Impact and preconditions.
- Relevant logs without secrets.

## Response process

Maintainers should acknowledge the report, assess severity and affected data, prepare and test a fix, rotate exposed credentials, and publish a version-safe summary after remediation.

## Known limitations

- Session IDs are not cryptographically authenticated.
- Public session defaults reduce isolation guarantees.
- No formal rate limiting was identified.
- Upload size and MIME allowlists are not defined in route validation.
- MongoDB and Redis availability is environment-dependent.
- URL ingestion is externally dependent.
- Browser/client state is not a security boundary.
- No security scanner or dependency audit pipeline is configured in the repository.
