"""
export_telemetry.py
===================
Walmerklx Cryptographic Audit DAG & SIEM Telemetry Exporter.

Extracts immutable causal DAG audit events from the Walmerklx security mesh database
and exports them into enterprise SIEM and cloud-native observability formats:
  1. ArcSight Common Event Format (CEF) — Splunk, HP ArcSight, IBM QRadar, Microsoft Sentinel
  2. OpenTelemetry (OTel) LogRecord v1 JSON — Datadog, Elastic, Grafana Loki, New Relic
  3. Forensic Audit CSV — Cryptographically verifiable tabular export for compliance officers

Features:
  - Merkle / Causal DAG integrity verification before export (detects any log tampering)
  - Configurable filtering by event type, agent identity, or limit count
  - Deterministic timestamps, parent XOR hash references, and signature preservation

Run from project root:
    python scripts/export_telemetry.py --format all --verify-integrity
"""

import os
import sys
import csv
import json
import sqlite3
import datetime
import argparse
from typing import Dict, List, Any, Optional

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_MESH_DIR = os.path.join(_PROJECT_ROOT, "Mesh")

if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)
if _MESH_DIR not in sys.path:
    sys.path.insert(0, _MESH_DIR)

from src.audit.verifier import DAGVerifier


# ANSI Colors
class Colors:
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BOLD = "\033[1m"
    RESET = "\033[0m"


def fetch_audit_events(db_path: str, limit: Optional[int] = None, event_type: Optional[str] = None) -> List[Dict[str, Any]]:
    """Fetches audit records from SQLite database."""
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"Database file not found: {db_path}")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    query = (
        "SELECT node_id, request_id, timestamp, event_type, agent_id, source, "
        "destination, parent_nodes, event_data, hash FROM audit_events"
    )
    params: list = []

    if event_type:
        query += " WHERE event_type LIKE ?"
        params.append(f"%{event_type}%")

    query += " ORDER BY timestamp ASC"

    if limit and limit > 0:
        query += f" LIMIT {int(limit)}"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    events = []
    for r in rows:
        events.append({
            "node_id": r[0],
            "request_id": r[1],
            "timestamp": float(r[2]),
            "timestamp_iso": datetime.datetime.fromtimestamp(float(r[2]), tz=datetime.timezone.utc).isoformat(),
            "event_type": r[3],
            "agent_id": r[4],
            "source": r[5],
            "destination": r[6],
            "parent_nodes": json.loads(r[7]) if r[7] else [],
            "event_data": json.loads(r[8]) if r[8] else {},
            "hash": r[9]
        })
    return events


def verify_database_integrity(db_path: str, events: List[Dict[str, Any]]) -> bool:
    """Verifies that all nodes in the causal DAG have untampered SHA3-256 hashes."""
    print(f"  Verifying cryptographic causal DAG hash integrity ({len(events)} nodes)...")
    verifier = DAGVerifier(db_path=db_path)
    corrupted_count = 0

    for ev in events:
        is_valid = verifier.verify_node(ev["node_id"])
        if not is_valid:
            corrupted_count += 1
            print(f"    {Colors.RED}[TAMPER DETECTED]{Colors.RESET} Node: {ev['node_id']} (Request: {ev['request_id']})")

    if corrupted_count == 0:
        print(f"    {Colors.GREEN}[INTEGRITY OK]{Colors.RESET} 100% of causal DAG nodes verified cryptographically valid.")
        return True
    else:
        print(f"    {Colors.RED}[INTEGRITY FAILED]{Colors.RESET} {corrupted_count} corrupted or tampered nodes detected!")
        return False


def export_cef(events: List[Dict[str, Any]], out_path: str):
    """Exports events to ArcSight Common Event Format (CEF)."""
    with open(out_path, "w", encoding="utf-8") as f:
        for ev in events:
            # CEF Header: CEF:Version|Device Vendor|Device Product|Device Version|Device Event Class ID|Name|Severity|Extension
            severity = "7" if "BLOCKED" in ev["event_type"] or "DENY" in ev["event_type"] else "3"
            event_name = ev["event_type"].replace("_", " ").title()
            
            # Extensions
            data_str = json.dumps(ev["event_data"]).replace("=", "\\=").replace("|", "\\|")
            ext = (
                f"src={ev['source']} dst={ev['destination']} act={ev['event_type']} "
                f"cs1Label=RequestId cs1={ev['request_id']} "
                f"cs2Label=DAGNodeId cs2={ev['node_id']} "
                f"cs3Label=CausalHash cs3={ev['hash']} "
                f"suser={ev['agent_id']} "
                f"msg={data_str}"
            )
            line = f"CEF:0|Walmerklx|SecurityMesh|1.0|{ev['event_type']}|{event_name}|{severity}|{ext}\n"
            f.write(line)
    print(f"  [OK] Exported {len(events)} events to CEF: {out_path}")


def export_otel(events: List[Dict[str, Any]], out_path: str):
    """Exports events to OpenTelemetry LogRecord v1 JSON."""
    log_records = []
    for ev in events:
        time_nano = int(ev["timestamp"] * 1e9)
        is_blocked = "BLOCKED" in ev["event_type"] or "DENY" in ev["event_type"]

        log_records.append({
            "timeUnixNano": str(time_nano),
            "observedTimeUnixNano": str(time_nano),
            "severityNumber": 17 if is_blocked else 9,  # ERROR(17) vs INFO(9)
            "severityText": "WARN" if is_blocked else "INFO",
            "body": {
                "stringValue": f"Zero-Trust Mesh Event: {ev['event_type']} from {ev['source']} to {ev['destination']}"
            },
            "attributes": [
                {"key": "walmerklx.node_id", "value": {"stringValue": ev["node_id"]}},
                {"key": "walmerklx.request_id", "value": {"stringValue": ev["request_id"]}},
                {"key": "walmerklx.event_type", "value": {"stringValue": ev["event_type"]}},
                {"key": "walmerklx.agent_id", "value": {"stringValue": ev["agent_id"]}},
                {"key": "walmerklx.source", "value": {"stringValue": ev["source"]}},
                {"key": "walmerklx.destination", "value": {"stringValue": ev["destination"]}},
                {"key": "walmerklx.causal_hash", "value": {"stringValue": ev["hash"]}},
                {"key": "walmerklx.parent_nodes", "value": {"stringValue": json.dumps(ev["parent_nodes"])}},
                {"key": "walmerklx.event_data", "value": {"stringValue": json.dumps(ev["event_data"])}}
            ]
        })

    otel_payload = {
        "resourceLogs": [
            {
                "resource": {
                    "attributes": [
                        {"key": "service.name", "value": {"stringValue": "walmerklx-security-mesh"}},
                        {"key": "service.namespace", "value": {"stringValue": "zero-trust"}},
                        {"key": "service.version", "value": {"stringValue": "1.0.0"}},
                        {"key": "deployment.environment", "value": {"stringValue": "production"}}
                    ]
                },
                "scopeLogs": [
                    {
                        "scope": {
                            "name": "walmerklx.audit.dag",
                            "version": "1.0.0"
                        },
                        "logRecords": log_records
                    }
                ]
            }
        ]
    }

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(otel_payload, f, indent=2)
    print(f"  [OK] Exported {len(events)} events to OpenTelemetry JSON: {out_path}")


def export_csv(events: List[Dict[str, Any]], out_path: str):
    """Exports events to tabular Forensic Audit CSV."""
    fieldnames = [
        "node_id", "request_id", "timestamp", "timestamp_iso",
        "event_type", "agent_id", "source", "destination",
        "parent_nodes", "event_data", "hash"
    ]

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for ev in events:
            writer.writerow({
                "node_id": ev["node_id"],
                "request_id": ev["request_id"],
                "timestamp": ev["timestamp"],
                "timestamp_iso": ev["timestamp_iso"],
                "event_type": ev["event_type"],
                "agent_id": ev["agent_id"],
                "source": ev["source"],
                "destination": ev["destination"],
                "parent_nodes": json.dumps(ev["parent_nodes"]),
                "event_data": json.dumps(ev["event_data"]),
                "hash": ev["hash"]
            })
    print(f"  [OK] Exported {len(events)} events to Forensic CSV: {out_path}")


def main():
    parser = argparse.ArgumentParser(description="Export Walmerklx Audit DAG records to SIEM formats.")
    parser.add_argument("--db-path", type=str, default="Mesh/walmerklx_audit.db", help="Path to audit SQLite database.")
    parser.add_argument("--format", "-f", choices=["cef", "otel", "csv", "all"], default="all", help="Target format.")
    parser.add_argument("--output-dir", "-o", type=str, default="DELIVERABLES/telemetry_exports", help="Output directory.")
    parser.add_argument("--limit", "-l", type=int, default=None, help="Maximum events to export.")
    parser.add_argument("--event-type", "-t", type=str, default=None, help="Filter by event type substring.")
    parser.add_argument("--verify-integrity", action="store_true", default=True, help="Verify DAG cryptographic hash integrity.")
    parser.add_argument("--no-verify", dest="verify_integrity", action="store_false", help="Skip DAG integrity verification.")
    args = parser.parse_args()

    print("\n" + "=" * 80)
    print(f"{Colors.BOLD}{Colors.CYAN}       WALMERKLX SIEM & OBSERVABILITY TELEMETRY EXPORTER{Colors.RESET}")
    print("=" * 80)
    print(f"Source Database:   {args.db_path}")
    print(f"Export Format:     {args.format.upper()}")
    print(f"Destination Dir:   {args.output_dir}")
    print("-" * 80)

    try:
        events = fetch_audit_events(args.db_path, limit=args.limit, event_type=args.event_type)
    except FileNotFoundError as e:
        print(f"{Colors.RED}[ERROR] {e}{Colors.RESET}")
        sys.exit(1)

    if not events:
        print(f"{Colors.YELLOW}[WARN] No audit events found in database matching criteria.{Colors.RESET}")
        sys.exit(0)

    print(f"Found {len(events)} audit records in database.")

    # Integrity verification
    if args.verify_integrity:
        integrity_ok = verify_database_integrity(args.db_path, events)
        if not integrity_ok:
            print(f"{Colors.RED}[ABORT] Export aborted due to log tampering / corruption detected!{Colors.RESET}")
            sys.exit(1)

    os.makedirs(args.output_dir, exist_ok=True)
    base_name = f"walmerklx_audit_telemetry_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"

    if args.format in ["cef", "all"]:
        cef_file = os.path.join(args.output_dir, f"{base_name}.cef")
        export_cef(events, cef_file)

    if args.format in ["otel", "all"]:
        otel_file = os.path.join(args.output_dir, f"{base_name}_otel.json")
        export_otel(events, otel_file)

    if args.format in ["csv", "all"]:
        csv_file = os.path.join(args.output_dir, f"{base_name}.csv")
        export_csv(events, csv_file)

    print("\n" + "=" * 80)
    print(f"{Colors.GREEN}[SUCCESS] Telemetry export completed successfully.{Colors.RESET}\n")


if __name__ == "__main__":
    main()
