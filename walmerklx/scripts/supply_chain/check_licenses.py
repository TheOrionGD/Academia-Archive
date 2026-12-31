#!/usr/bin/env python3
"""License compliance scanner for Walmerklx.

Checks:
  1. npm lockfile (`walmerklx-console/package-lock.json`) package license metadata.
  2. Policy file (`security/license-policy.json`) allowlist/denylist.

Exits non-zero if any denied SPDX license is detected.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path


def _is_package_excepted(pkg_path: str, version: str, lic: str, exceptions: list[dict], today: dt.date) -> bool:
    for exc in exceptions:
        if not isinstance(exc, dict):
            continue
        if (
            exc.get("package") == pkg_path
            and str(exc.get("version", "")) == version
            and str(exc.get("license", "")) == lic
        ):
            try:
                created = dt.date.fromisoformat(str(exc["created_at"]))
                expires = dt.date.fromisoformat(str(exc["expires_at"]))
            except (KeyError, ValueError):
                return False
            if (
                expires >= today
                and expires >= created
                and (expires - created).days <= 90
                and str(exc.get("owner", "")).strip()
                and str(exc.get("justification", "")).strip()
            ):
                return True
    return False


def check_npm_lockfile(
    lockfile_path: Path,
    policy: dict,
    *,
    excepted_out: list[str] | None = None,
) -> tuple[list[str], list[str]]:
    allowed = set(policy.get("allowed_licenses", []))
    denied = set(policy.get("denied_licenses", []))
    exceptions = policy.get("package_exceptions", []) or []
    today = dt.date.today()
    data = json.loads(lockfile_path.read_text(encoding="utf-8"))
    packages = data.get("packages", {})

    violations: list[str] = []
    warnings: list[str] = []

    for pkg_path, meta in packages.items():
        if not pkg_path or not isinstance(meta, dict):
            continue
        lic = meta.get("license")
        version = str(meta.get("version", ""))
        if not lic:
            if policy.get("require_review_for_unknown"):
                warnings.append(f"{pkg_path}: license metadata missing")
            continue
        # Handle simple OR expressions conservatively (pass if any branch allowed, fail if all denied)
        if isinstance(lic, str):
            normalized = lic.strip().strip("()")
            if normalized in denied:
                if _is_package_excepted(pkg_path, version, normalized, exceptions, today):
                    if excepted_out is not None:
                        excepted_out.append(f"{pkg_path}@{version}: excepted '{lic}' (time-limited)")
                else:
                    violations.append(f"{pkg_path}: denied license '{lic}'")
            elif normalized not in allowed:
                parts = [p.strip().strip("()") for p in normalized.split(" OR ")]
                if any(p in allowed for p in parts):
                    continue
                if all(p in denied for p in parts):
                    if _is_package_excepted(pkg_path, version, normalized, exceptions, today):
                        if excepted_out is not None:
                            excepted_out.append(f"{pkg_path}@{version}: excepted '{lic}' (time-limited)")
                    else:
                        violations.append(f"{pkg_path}: denied license '{lic}'")
                else:
                    warnings.append(f"{pkg_path}: non-allowlisted license '{lic}' requires review")
    return violations, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check dependency licenses against security/license-policy.json")
    parser.add_argument("--policy", type=Path, default=Path("security/license-policy.json"))
    parser.add_argument("--npm-lock", type=Path, default=Path("walmerklx-console/package-lock.json"))
    parser.add_argument("--strict-unknown", action="store_true", help="Fail on unknown/non-allowlisted licenses too")
    args = parser.parse_args(argv)

    policy = json.loads(args.policy.read_text(encoding="utf-8"))
    excepted: list[str] = []
    violations, warnings = check_npm_lockfile(args.npm_lock, policy, excepted_out=excepted)

    for exc in excepted:
        print(f"[EXCEPTED] {exc}", file=sys.stderr)
    for warn in warnings:
        print(f"[REVIEW] {warn}", file=sys.stderr)
    for viol in violations:
        print(f"[DENIED] {viol}", file=sys.stderr)

    if violations or (args.strict_unknown and warnings):
        print(
            f"License scan FAILED: {len(violations)} denied, {len(warnings)} review item(s), {len(excepted)} excepted.",
            file=sys.stderr,
        )
        return 1

    print(f"License scan PASSED ({len(warnings)} review item(s), {len(excepted)} excepted, 0 denied).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
