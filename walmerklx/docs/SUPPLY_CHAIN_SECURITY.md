# Software Supply Chain Security — Walmerklx

This document describes Walmerklx's software supply chain architecture aligned with:
- **[SLSA v1.1](https://slsa.dev/blog/2025/04/slsa-v1.1)** — Build Level 3 target for production artifacts.
- **[OpenSSF Scorecard](https://scorecard.dev/)** — Automated repository and build security posture measurement.

## 1. Control Matrix

| Control | Implementation | Location |
| :--- | :--- | :--- |
| Protected branches | GitHub Ruleset (linear history, no force-push, no deletion, strict checks) | `.github/RULESET.json` |
| Mandatory reviews | 2 approvals + CODEOWNERS review + dismiss stale approvals + last-push approval | `.github/CODEOWNERS`, `.github/RULESET.json` |
| Signed commits / verified identities | `required_signatures` rule + Sigstore OIDC keyless signing for releases | `.github/RULESET.json`, `.github/workflows/release-slsa.yml` |
| Dependency lockfiles | Pinned Python lockfile + npm lockfile (`npm ci --ignore-scripts`) | `requirements-services.lock`, `walmerklx-console/package-lock.json` |
| Automated dependency updates | Dependabot weekly grouped updates with 7-day cooldown | `.github/dependabot.yml` |
| Secret scanning | Gitleaks with custom Walmerklx rules + allowlist | `.gitleaks.toml`, `.github/workflows/ci-security.yml` |
| SAST | CodeQL (Python + JS/TS), Bandit (Python), Semgrep | `.github/workflows/ci-security.yml` |
| DAST | OWASP ZAP baseline scan against `walmerklx-console` and `walmerklx-gateway` | `.github/workflows/dast.yml` |
| Container image scanning | Trivy (`CRITICAL,HIGH`, `--ignore-unfixed=false`) before push/release | `.github/workflows/release-slsa.yml` |
| SBOM generation | Syft SPDX JSON + CycloneDX JSON attached to every release & container | `.github/workflows/release-slsa.yml` |
| License scanning | SPDX allowlist/denylist enforced against lockfile | `security/license-policy.json`, `scripts/supply_chain/check_licenses.py` |
| Reproducible builds | `SOURCE_DATE_EPOCH`, `PYTHONHASHSEED=0`, pinned base images, locked deps | `**/Dockerfile`, `.github/workflows/release-slsa.yml` |
| Signed containers & installers | Sigstore Cosign keyless OIDC for images/blobs; Authenticode for Windows `.exe` | `.github/workflows/release-slsa.yml`, `walmerklx-console/electron-builder.json` |
| Build provenance attestations | SLSA v1.1 provenance via `actions/attest-build-provenance` + Buildx `provenance: mode=max` | `.github/workflows/release-slsa.yml` |
| Release verification | `SHA256SUMS`, Cosign signature + SBOM attestation verify, `verify_release.py` | `scripts/supply_chain/verify_release.py`, `verify-and-publish-release` job |
| OpenSSF Scorecard | Scheduled + push analysis with SARIF upload & published results | `.github/workflows/scorecard.yml` |
| Vulnerability exception gate | Fail-closed Critical/High gate requiring non-expired (<=90d) approved exceptions | `security/exceptions.yaml`, `scripts/supply_chain/check_exceptions.py` |

## 2. One-Time GitHub Repository Setup

Because this repository is initialized locally without a GitHub remote connected in this environment, apply these repository-level settings once pushed to GitHub:

1. **Apply the protected branch ruleset**:
   ```bash
   gh api --method POST repos/TheOrionGD/Academia-Archive/rulesets --input .github/RULESET.json
   ```
2. **Pin all GitHub Actions `uses:` references to verified 40-char commit SHAs** (for Scorecard `Pinned-Dependencies` 10/10):
   ```bash
   # Using pinact (https://github.com/suzuki-shunsuke/pinact)
   pinact run
   ```
3. **Configure Windows code signing secrets** for signed Electron installers:
   - `WIN_CSC_LINK`: Base64-encoded `.pfx` code signing certificate.
   - `WIN_CSC_KEY_PASSWORD`: Certificate password.
   - The release workflow fails closed if `WIN_CSC_LINK` is missing.
4. **Enable GitHub security features**:
   - Private vulnerability reporting
   - Secret scanning & push protection
   - Dependabot alerts & security updates
   - Immutable releases (if available for your repo plan)
5. **Generate full Python SHA-256 hashes** on Linux/CI if you want `--require-hashes` enforcement in `requirements-services.lock`:
   ```bash
   pip-compile --generate-hashes --output-file=requirements-services.lock requirements-services.in
   ```

## 3. Verifying Releases

### Local bundle verification
```bash
python scripts/supply_chain/verify_release.py path/to/release-bundle
```

### Online cryptographic verification (GitHub Attestations + Sigstore Cosign)
```bash
# Verify GitHub SLSA v1.1 provenance attestation on an installer
gh attestation verify Walmerklx-Setup-1.0.0.exe --repo TheOrionGD/Academia-Archive

# Verify container image signature by immutable digest
cosign verify ghcr.io/theoriongd/walmerklx/walmerklx-gateway@sha256:<DIGEST> \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  --certificate-identity-regexp '^https://github.com/TheOrionGD/Academia-Archive/'

# Verify attached SPDX SBOM attestation on container image
cosign verify-attestation --type spdxjson \
  ghcr.io/theoriongd/walmerklx/walmerklx-gateway@sha256:<DIGEST> \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  --certificate-identity-regexp '^https://github.com/TheOrionGD/Academia-Archive/'
```

## 4. Vulnerability Exception Process

1. Prefer upgrading the vulnerable dependency or base image.
2. If no fix is available or an upgrade is temporarily blocked, open a PR adding an entry to `security/exceptions.yaml` with **all required fields**: `id`, `package`, `severity`, `component`, `reason`, `mitigation`, `owner`, `approved_by`, `created_at`, `expires_at` (maximum 90 days).
3. A CODEOWNER review is mandatory for changes to `security/exceptions.yaml`.
4. `scripts/supply_chain/check_exceptions.py` fails closed on missing fields, expired dates, or durations exceeding 90 days.

## 5. SLSA v1.1 Build Level 3 Notes

To satisfy SLSA v1.1 Build Level 3:
- Production artifacts are built on **ephemeral, isolated GitHub-hosted runners** (`ubuntu-latest`, `windows-latest`) triggered strictly by SemVer tags or controlled `workflow_dispatch`.
- Container images are scanned **before** push and referenced by **immutable SHA-256 digests**.
- Build provenance is generated outside the build step via `actions/attest-build-provenance` (GitHub OIDC-signed in-toto v1 / SLSA v1.1 predicate) and recorded in the transparency log.
- Release promotion runs in a separate `verify-and-publish-release` job that verifies checksums, Cosign signatures, and SBOM attestations before creating the GitHub Release.
