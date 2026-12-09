# Security Policy — Texnlporx

## Supported versions

No release/versioning or supported-version policy is defined in the repository. Do not assume that a particular release receives security fixes; coordinate with maintainers about the current branch before relying on support.

## Verified security-relevant behavior

- The Python library and CLI are local processing code; no outbound application API client or HTTP server was found.
- No authentication, authorization, account system, database, or secret-management configuration was found.
- The pipeline has a process-local cache, enabled by default, which retains input-keyed results in memory until eviction or process exit.
- `nltk_helper.py` can attempt to download NLTK data. This requires an external resource and should be considered when running in restricted or offline environments.
- The browser stylesheet imports Google Fonts, which can cause the browser to request an external asset.
- File parsing is implemented for text, CSV, JSON, and PDF inputs. The repository does not implement a parser sandbox or define input-size limits.
- No environment variables are read by the inspected application source; see [.env.example](.env.example).

These are implementation observations, not a security certification or guarantee. Review the [architecture](ARCHITECTURE.md) and [technology stack](TECH_STACK.md) for broader implementation context.

## Vulnerability reporting

Do not post sensitive vulnerability details, proof-of-concept exploit code, or private data in a public issue. A private vulnerability-reporting channel is not documented in this repository. If GitHub's private vulnerability reporting is enabled for the repository, use that facility; its availability has not been verified. Otherwise, contact a maintainer through a trusted private channel and ask them to confirm receipt. Maintainers should document a confidential reporting route.

## Response and disclosure

The repository does not define response-time targets or a coordinated disclosure schedule. A maintainer should acknowledge a report, assess impact and affected code, coordinate a fix and validation, and agree on disclosure timing with the reporter. Avoid publishing details before users have had a reasonable opportunity to receive a fix.

## Known limitations

No dependency scanning, CI security checks, deployment controls, or formal security test suite were identified. The actual dependency state and runtime behavior have not been independently verified as part of this documentation task.

Related: [README](README.md) · [Contributing](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Environment template](.env.example)
