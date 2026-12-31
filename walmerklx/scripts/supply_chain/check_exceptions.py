#!/usr/bin/env python3
"""Fail-closed vulnerability gate enforcing security/exceptions.yaml.

Accepts JSON reports produced by:
  - Trivy (`trivy fs --format json` / `trivy image --format json`)
  - npm audit (`npm audit --json`)
  - pip-audit (`pip-audit --format json`)
  - Generic normalized JSON (`{"findings": [{"id": ..., "package": ..., "severity": ...}]}`)

Exits non-zero if ANY CRITICAL or HIGH finding lacks a valid, non-expired,
fully documented exception in `security/exceptions.yaml`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError as exc:  # pragma: no cover
    raise SystemExit("PyYAML is required to run check_exceptions.py") from exc

GATED_SEVERITIES = {"CRITICAL", "HIGH"}
REQUIRED_EXCEPTION_FIELDS = (
    "id",
    "package",
    "severity",
    "component",
    "reason",
    "mitigation",
    "owner",
    "approved_by",
    "created_at",
    "expires_at",
)


def parse_iso_date(value: Any, field: str, entry_id: str) -> dt.date:
    if not isinstance(value, str):
        raise ValueError(f"Exception {entry_id}: '{field}' must be an ISO YYYY-MM-DD string")
    return dt.date.fromisoformat(value.strip())


def load_exceptions(exceptions_path: Path, today: dt.date | None = None) -> tuple[list[dict[str, Any]], list[str]]:
    today = today or dt.date.today()
    raw = yaml.safe_load(exceptions_path.read_text(encoding="utf-8")) or {}
    entries = raw.get("exceptions")
    if entries is None:
        return [], ["exceptions file missing top-level 'exceptions' list"]
    if not isinstance(entries, list):
        return [], ["'exceptions' must be a YAML list"]

    valid: list[dict[str, Any]] = []
    errors: list[str] = []

    for idx, entry in enumerate(entries):
        if not isinstance(entry, dict):
            errors.append(f"exceptions[{idx}] must be a mapping")
            continue
        entry_id = str(entry.get("id", f"<index {idx}>"))
        missing = [f for f in REQUIRED_EXCEPTION_FIELDS if not str(entry.get(f, "")).strip()]
        if missing:
            errors.append(f"Exception {entry_id} missing required fields: {', '.join(missing)}")
            continue
        severity = str(entry["severity"]).upper()
        if severity not in GATED_SEVERITIES:
            errors.append(f"Exception {entry_id} has non-gated severity '{severity}' (expected CRITICAL or HIGH)")
            continue
        try:
            created = parse_iso_date(entry["created_at"], "created_at", entry_id)
            expires = parse_iso_date(entry["expires_at"], "expires_at", entry_id)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        if expires < created:
            errors.append(f"Exception {entry_id} expires_at ({expires}) is before created_at ({created})")
            continue
        if (expires - created).days > 90:
            errors.append(f"Exception {entry_id} duration exceeds 90-day maximum ({(expires - created).days} days)")
            continue
        if expires < today:
            errors.append(f"Exception {entry_id} expired on {expires}")
            continue
        normalized = dict(entry)
        normalized["id"] = str(entry["id"]).strip()
        normalized["package"] = str(entry["package"]).strip()
        normalized["severity"] = severity
        normalized["component"] = str(entry["component"]).strip()
        valid.append(normalized)

    return valid, errors


def extract_findings(report: dict[str, Any], source_name: str) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []

    # 1. Trivy JSON format
    if isinstance(report.get("Results"), list):
        for result in report["Results"]:
            target = str(result.get("Target", source_name))
            for vuln in result.get("Vulnerabilities") or []:
                sev = str(vuln.get("Severity", "")).upper()
                if sev in GATED_SEVERITIES:
                    findings.append(
                        {
                            "id": str(vuln.get("VulnerabilityID", "UNKNOWN")),
                            "package": str(vuln.get("PkgName", "UNKNOWN")),
                            "severity": sev,
                            "component": target,
                            "version": str(vuln.get("InstalledVersion", "")),
                        }
                    )
        return findings

    # 2. npm audit JSON format v2
    if isinstance(report.get("vulnerabilities"), dict):
        for pkg_name, vuln in report["vulnerabilities"].items():
            if not isinstance(vuln, dict):
                continue
            sev = str(vuln.get("severity", "")).upper()
            if sev not in GATED_SEVERITIES:
                continue
            via_items = vuln.get("via") or []
            advisory_ids: list[str] = []
            for item in via_items:
                if isinstance(item, dict):
                    advisory_id = item.get("source") or item.get("url") or item.get("name")
                    if advisory_id:
                        advisory_ids.append(str(advisory_id))
            findings.append(
                {
                    "id": advisory_ids[0] if advisory_ids else f"NPM-{pkg_name}",
                    "package": str(pkg_name),
                    "severity": sev,
                    "component": source_name,
                    "version": str(vuln.get("range", "")),
                }
            )
        return findings

    # 3. pip-audit JSON format
    if isinstance(report.get("dependencies"), list):
        for dep in report["dependencies"]:
            pkg = str(dep.get("name", "UNKNOWN"))
            ver = str(dep.get("version", ""))
            for vuln in dep.get("vulns") or []:
                # pip-audit does not always include severity; treat unreported as HIGH (fail-closed)
                sev = str(vuln.get("severity", "HIGH")).upper()
                if sev in GATED_SEVERITIES:
                    findings.append(
                        {
                            "id": str(vuln.get("id", "UNKNOWN")),
                            "package": pkg,
                            "severity": sev,
                            "component": source_name,
                            "version": ver,
                        }
                    )
        return findings

    # 4. Generic normalized format
    if isinstance(report.get("findings"), list):
        for item in report["findings"]:
            if not isinstance(item, dict):
                continue
            sev = str(item.get("severity", "")).upper()
            if sev in GATED_SEVERITIES:
                findings.append(
                    {
                        "id": str(item.get("id", "UNKNOWN")),
                        "package": str(item.get("package", "UNKNOWN")),
                        "severity": sev,
                        "component": str(item.get("component", source_name)),
                        "version": str(item.get("version", "")),
                    }
                )
        return findings

    return findings


def is_excepted(finding: dict[str, str], exceptions: list[dict[str, Any]]) -> bool:
    for exc in exceptions:
        id_match = exc["id"] == finding["id"]
        pkg_match = exc["package"] == "*" or exc["package"] == finding["package"]
        comp_match = exc["component"] == "*" or exc["component"] in finding["component"]
        sev_match = exc["severity"] == finding["severity"]
        if id_match and pkg_match and comp_match and sev_match:
            return True
    return False


def evaluate_reports(
    report_paths: list[Path],
    exceptions_path: Path,
    today: dt.date | None = None,
) -> tuple[bool, list[dict[str, str]], list[str]]:
    exceptions, exc_errors = load_exceptions(exceptions_path, today=today)
    unexcepted: list[dict[str, str]] = []

    for rpath in report_paths:
        data = json.loads(rpath.read_text(encoding="utf-8"))
        for finding in extract_findings(data, rpath.name):
            if not is_excepted(finding, exceptions):
                unexcepted.append(finding)

    passed = not exc_errors and not unexcepted
    return passed, unexcepted, exc_errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Gate Critical/High vulnerabilities against security/exceptions.yaml")
    parser.add_argument("--exceptions", type=Path, default=Path("security/exceptions.yaml"))
    parser.add_argument("--reports", type=Path, nargs="+", required=True)
    args = parser.parse_args(argv)

    passed, unexcepted, exc_errors = evaluate_reports(args.reports, args.exceptions)

    for err in exc_errors:
        print(f"[EXCEPTION ERROR] {err}", file=sys.stderr)
    for item in unexcepted:
        print(
            f"[BLOCKED] {item['severity']} {item['id']} in {item['package']} "
            f"(component={item['component']}) has no valid documented exception",
            file=sys.stderr,
        )

    if not passed:
        print(
            f"Vulnerability gate FAILED: {len(unexcepted)} unexcepted finding(s), "
            f"{len(exc_errors)} exception policy error(s).",
            file=sys.stderr,
        )
        return 1

    print(f"Vulnerability gate PASSED across {len(args.reports)} report(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
