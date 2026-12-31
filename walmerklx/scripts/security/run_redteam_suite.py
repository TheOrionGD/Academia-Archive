#!/usr/bin/env python3
"""Automated internal adversarial red-team & security regression runner.

Executes Walmerklx's security, AI safety evaluation, and 30-attack regression
test suites and writes a SHA-256-fingerprinted JSON attestation report.

Note: This automates internal technical verification only; it does not replace
a signed third-party external penetration test for GA compliance.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

REPO_ROOT = Path(__file__).resolve().parents[2]
REPORT_PATH = REPO_ROOT / "security" / "redteam_report.json"

SUITES: List[tuple[str, List[str]]] = [
    ("security", ["tests/security", "-m", "security", "-q"]),
    ("ai_eval", ["tests/ai_eval", "-m", "ai_eval", "-q"]),
    ("regression_30_attacks", ["tests/regression", "-m", "regression", "-q"]),
]


def run_suite(name: str, pytest_args: List[str]) -> Dict[str, object]:
    cmd = [sys.executable, "-m", "pytest", *pytest_args]
    proc = subprocess.run(
        cmd,
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    summary_line = ""
    for line in reversed((proc.stdout or "").splitlines()):
        if line.strip():
            summary_line = line.strip()
            break
    return {
        "suite": name,
        "command": " ".join(pytest_args),
        "passed": proc.returncode == 0,
        "returncode": proc.returncode,
        "summary": summary_line or (proc.stderr or "").strip()[:200],
    }


def main() -> int:
    results = [run_suite(name, args) for name, args in SUITES]
    all_passed = all(bool(r["passed"]) for r in results)

    report = {
        "schema": "walmerklx-redteam-report/v1",
        "scope": "automated_internal_adversarial_regression",
        "external_attestation": False,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "overall_status": "PASS" if all_passed else "FAIL",
        "suites": results,
    }
    canonical = json.dumps(report, sort_keys=True, indent=2).encode("utf-8")
    report["report_sha256"] = hashlib.sha256(canonical).hexdigest()

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(f"[RedTeam] {report['overall_status']} | report={REPORT_PATH.relative_to(REPO_ROOT)}")
    for r in results:
        print(f"  - {r['suite']}: {'PASS' if r['passed'] else 'FAIL'} ({r['summary']})")
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
