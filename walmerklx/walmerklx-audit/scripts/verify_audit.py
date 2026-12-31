#!/usr/bin/env python3
"""Release & startup validation CLI for the Walmerklx append-only audit ledger.

Exits 0 when all tenant hash chains, DAG links, Merkle roots, Ed25519 batch
signatures, external anchors, and clock synchronization checks pass.
Exits 1 on any tampering, missing anchor, invalid signature, or critical clock skew.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

_SERVICE_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _SERVICE_ROOT not in sys.path:
    sys.path.insert(0, _SERVICE_ROOT)

from audit.ledger import AuditLedger  # noqa: E402
from audit.storage import FileSystemAnchorSink  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Walmerklx audit ledger integrity for startup/release gates.")
    parser.add_argument(
        "--db-path",
        default=os.getenv("WALMERKLX_AUDIT_DB_PATH", os.path.join(_SERVICE_ROOT, "data", "walmerklx_audit_ledger.db")),
        help="Path to the audit SQLite database.",
    )
    parser.add_argument(
        "--anchor-dir",
        default=os.getenv("WALMERKLX_AUDIT_ANCHOR_DIR"),
        help="Optional external anchor directory override.",
    )
    parser.add_argument("--skip-anchors", action="store_true", help="Skip external anchor file verification.")
    parser.add_argument("--json", action="store_true", help="Emit JSON report.")
    args = parser.parse_args()

    anchor_sink = FileSystemAnchorSink(args.anchor_dir) if args.anchor_dir else None
    ledger = AuditLedger(db_path=args.db_path, anchor_sink=anchor_sink)
    report = ledger.verify_all(verify_anchors=not args.skip_anchors)

    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        status = "PASS" if report["valid"] else "FAIL"
        print(f"[AuditVerify] {status} | tenants={report['tenants_checked']} | clock={report['clock_sync']['status']}")
        for tid, res in report["tenants"].items():
            state = "OK" if res["valid"] else f"BROKEN ({res.get('reason')})"
            print(
                f"  - {tid}: {state} "
                f"(events={res.get('events_checked', 0)}, batches={res.get('batches_checked', 0)}, "
                f"anchors={res.get('anchors_checked', 0)})"
            )

    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
