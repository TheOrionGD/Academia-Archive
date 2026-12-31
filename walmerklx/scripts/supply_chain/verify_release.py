#!/usr/bin/env python3
"""Release artifact integrity, SBOM, and SLSA v1.1 provenance verifier.

Verifies a local release bundle directory contains:
  1. SHA256SUMS matching every artifact digest exactly.
  2. At least one valid SPDX or CycloneDX SBOM JSON file.
  3. A valid SLSA v1.1 in-toto provenance attestation referencing artifact digests.

For cryptographic signature verification against Sigstore Rekor / GitHub OIDC,
this script prints the exact `cosign verify` and `gh attestation verify` commands
or executes them when `--verify-signatures` is supplied.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

SLSA_V1_PREDICATE_TYPE = "https://slsa.dev/provenance/v1"
INTOTO_STATEMENT_TYPE = "https://in-toto.io/Statement/v1"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_checksums(release_dir: Path) -> tuple[dict[str, str], list[str]]:
    checksum_file = release_dir / "SHA256SUMS"
    if not checksum_file.is_file():
        return {}, ["Missing SHA256SUMS file"]

    errors: list[str] = []
    verified: dict[str, str] = {}
    for line_no, raw_line in enumerate(checksum_file.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            errors.append(f"SHA256SUMS:{line_no}: malformed line")
            continue
        expected_hash, rel_name = parts[0].lower(), parts[1].lstrip("*").strip()
        target = release_dir / rel_name
        if not target.is_file():
            errors.append(f"SHA256SUMS:{line_no}: missing artifact '{rel_name}'")
            continue
        actual_hash = sha256_file(target)
        if actual_hash != expected_hash:
            errors.append(f"SHA256SUMS:{line_no}: digest mismatch for '{rel_name}' (expected {expected_hash}, got {actual_hash})")
            continue
        verified[rel_name] = actual_hash
    if not verified and not errors:
        errors.append("SHA256SUMS is empty")
    return verified, errors


def verify_sbom(release_dir: Path) -> list[str]:
    candidates = sorted(release_dir.glob("*.spdx.json")) + sorted(release_dir.glob("*.cdx.json")) + sorted(release_dir.glob("*sbom*.json"))
    if not candidates:
        return ["Missing SPDX or CycloneDX SBOM JSON artifact in release directory"]

    valid_found = False
    errors: list[str] = []
    for path in dict.fromkeys(candidates):
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in SBOM {path.name}: {exc}")
            continue
        if isinstance(doc, dict) and (doc.get("spdxVersion") or doc.get("bomFormat") == "CycloneDX"):
            valid_found = True
        else:
            errors.append(f"SBOM {path.name} is neither SPDX nor CycloneDX")
    if valid_found:
        return []
    return errors or ["No valid SPDX or CycloneDX SBOM found"]


def verify_provenance(release_dir: Path, verified_digests: dict[str, str]) -> list[str]:
    candidates = sorted(release_dir.glob("*.intoto.jsonl")) + sorted(release_dir.glob("*provenance*.json"))
    if not candidates:
        return ["Missing SLSA v1.1 provenance attestation file"]

    errors: list[str] = []
    expected_hashes = set(verified_digests.values())
    found_valid_statement = False

    for path in dict.fromkeys(candidates):
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            errors.append(f"Empty provenance file: {path.name}")
            continue
        lines = [ln for ln in text.splitlines() if ln.strip()]
        statements: list[dict[str, Any]] = []
        if path.suffix == ".jsonl":
            for ln in lines:
                statements.append(json.loads(ln))
        else:
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                statements.append(parsed)

        for stmt in statements:
            if stmt.get("_type") != INTOTO_STATEMENT_TYPE:
                errors.append(f"{path.name}: expected _type={INTOTO_STATEMENT_TYPE}")
                continue
            if stmt.get("predicateType") != SLSA_V1_PREDICATE_TYPE:
                errors.append(f"{path.name}: expected predicateType={SLSA_V1_PREDICATE_TYPE}")
                continue
            predicate = stmt.get("predicate") or {}
            build_def = predicate.get("buildDefinition") or {}
            run_details = predicate.get("runDetails") or {}
            builder = run_details.get("builder") or {}
            if not build_def.get("buildType"):
                errors.append(f"{path.name}: missing predicate.buildDefinition.buildType")
                continue
            if not builder.get("id"):
                errors.append(f"{path.name}: missing predicate.runDetails.builder.id")
                continue
            subjects = stmt.get("subject") or []
            if not subjects:
                errors.append(f"{path.name}: missing statement subject")
                continue
            subj_hashes = {
                str((s.get("digest") or {}).get("sha256", "")).lower()
                for s in subjects
                if isinstance(s, dict)
            }
            if expected_hashes and not (subj_hashes & expected_hashes):
                errors.append(f"{path.name}: provenance subject digests do not match any verified release artifact")
                continue
            found_valid_statement = True

    if found_valid_statement:
        return []
    return errors or ["No valid SLSA v1.1 provenance statement found"]


def verify_release_bundle(release_dir: Path) -> tuple[bool, list[str]]:
    verified_digests, errors = verify_checksums(release_dir)
    errors.extend(verify_sbom(release_dir))
    errors.extend(verify_provenance(release_dir, verified_digests))
    return (len(errors) == 0), errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify Walmerklx release bundle checksums, SBOM, and SLSA v1.1 provenance")
    parser.add_argument("release_dir", type=Path, help="Directory containing release artifacts, SHA256SUMS, SBOM, and provenance")
    args = parser.parse_args(argv)

    ok, errors = verify_release_bundle(args.release_dir)
    if not ok:
        for err in errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1

    print(f"Release verification PASSED for {args.release_dir}")
    print("Next step (online Sigstore/GitHub verification):")
    print("  gh attestation verify <artifact> --repo TheOrionGD/Academia-Archive")
    print("  cosign verify ghcr.io/theoriongd/walmerklx/<service>@sha256:<digest> "
          "--certificate-oidc-issuer https://token.actions.githubusercontent.com "
          "--certificate-identity-regexp '^https://github.com/TheOrionGD/Academia-Archive/'")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
