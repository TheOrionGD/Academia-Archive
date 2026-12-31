# Security Policy

For architecture details, see [docs/SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md).
For disclosure expectations and SLAs, see [docs/governance/VULNERABILITY_DISCLOSURE_POLICY.md](docs/governance/VULNERABILITY_DISCLOSURE_POLICY.md).
For software supply chain controls (SLSA v1.1 Build Level 3, OpenSSF Scorecard, signing, SBOMs, and vulnerability gating), see [docs/SUPPLY_CHAIN_SECURITY.md](docs/SUPPLY_CHAIN_SECURITY.md).

## Reporting a Vulnerability

Please **do not** open a public issue with exploitable details.

- Use GitHub Private Vulnerability Reporting on this repository (Security → Advisories → Report a vulnerability).
- If private reporting is unavailable, contact the maintainer via [TheOrionGD](https://github.com/TheOrionGD) to establish a private disclosure channel.

Include:
1. Affected component or artifact (container image digest, Electron installer version, or source path).
2. Minimal reproduction steps.
3. Security impact assessment.
4. Logs with all secrets, tokens, and personal data removed.

## Vulnerability Gate Policy

- **No Critical or High vulnerabilities** may ship in a production release without a documented, non-expired, owner-approved exception recorded in [`security/exceptions.yaml`](security/exceptions.yaml).
- Every release ships with an SPDX and CycloneDX SBOM, Sigstore Cosign signatures, and SLSA v1.1 Build Level 3 provenance attestations.
