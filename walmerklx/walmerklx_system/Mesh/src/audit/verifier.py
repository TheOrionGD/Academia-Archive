import sqlite3
import json
import hashlib
from typing import List, Dict, Optional, Any

class DAGVerifier:
    """
    Verifies the integrity of the cryptographic audit DAG.
    Re-computes H(v) = SHA3-256(canonical_data || XOR(parent_hashes))
    for every node and compares against the stored hash.
    """

    def __init__(self, db_path: str = "audit_dag.db", provenance_db_path: str = "walmerklx_provenance.db"):
        self.db_path = db_path
        self.provenance_db_path = provenance_db_path

    def _xor_hex_strings(self, hex_strings: List[str]) -> str:
        if not hex_strings:
            return "00" * 32
        result = int(hex_strings[0], 16)
        for h in hex_strings[1:]:
            result ^= int(h, 16)
        return format(result, '064x')

    def verify_node(self, node_id: str) -> bool:
        """Verify a single DAG node's hash integrity."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT request_id, timestamp, event_type, agent_id, source, "
            "destination, parent_nodes, event_data, hash FROM audit_events WHERE node_id=?",
            (node_id,)
        )
        row = cursor.fetchone()
        if not row:
            conn.close()
            return False

        (request_id, timestamp, event_type, agent_id, source,
         destination, parent_nodes_json, event_data_json, stored_hash) = row
        parent_nodes = json.loads(parent_nodes_json)

        # Fetch parent hashes
        parent_hashes = []
        for p in parent_nodes:
            cursor.execute("SELECT hash FROM audit_events WHERE node_id=?", (p,))
            p_row = cursor.fetchone()
            if p_row:
                parent_hashes.append(p_row[0])
            else:
                conn.close()
                return False  # Broken chain

        conn.close()

        parents_xor = self._xor_hex_strings(parent_hashes)
        canonical_data = json.dumps({
            "request_id": request_id,
            "timestamp": timestamp,
            "event_type": event_type,
            "agent_id": agent_id,
            "source": source,
            "destination": destination,
            "event_data": json.loads(event_data_json),
        }, sort_keys=True, separators=(',', ':'))

        hasher = hashlib.sha3_256()
        hasher.update(canonical_data.encode('utf-8'))
        hasher.update(parents_xor.encode('utf-8'))
        recalculated = hasher.hexdigest()

        return recalculated == stored_hash

    def verify_dag(self) -> dict:
        """Verify all nodes in the DAG. Returns a summary report."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT node_id FROM audit_events ORDER BY timestamp ASC")
        nodes = [row[0] for row in cursor.fetchall()]
        conn.close()

        results: Dict[str, Any] = {
            "total": len(nodes),
            "valid": 0,
            "invalid": 0,
            "invalid_nodes": []
        }
        for node in nodes:
            if self.verify_node(node):
                results["valid"] += 1
            else:
                results["invalid"] += 1
                results["invalid_nodes"].append(node)

        results["integrity"] = "INTACT" if results["invalid"] == 0 else "TAMPERED"
        return results

    def trace_request(self, request_id: str) -> List[Dict]:
        """
        Retrieve all audit events for a given request_id, ordered by timestamp.
        Provides the full forensic event chain for a single request.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT node_id, timestamp, event_type, agent_id, source, "
            "destination, parent_nodes, event_data, hash "
            "FROM audit_events WHERE request_id=? ORDER BY timestamp ASC",
            (request_id,)
        )
        rows = cursor.fetchall()
        conn.close()

        trace = []
        for row in rows:
            (node_id, timestamp, event_type, agent_id, source,
             destination, parent_nodes_json, event_data_json, hash_val) = row
            trace.append({
                "node_id": node_id,
                "timestamp": timestamp,
                "event_type": event_type,
                "agent_id": agent_id,
                "source": source,
                "destination": destination,
                "parent_nodes": json.loads(parent_nodes_json),
                "event_data": json.loads(event_data_json),
                "hash": hash_val,
                "hash_valid": self.verify_node(node_id),
            })
        return trace

    def trace_attack(self, request_id: str) -> Dict:
        """
        Full forensic attack trace — retrieves the event chain and
        annotates each event with its security significance.
        """
        events = self.trace_request(request_id)
        if not events:
            return {"request_id": request_id, "found": False, "events": []}

        # Extract the final decision event
        final = next(
            (e for e in reversed(events) if e["event_type"] == "INTERCEPT_DECISION"),
            None
        )

        decision = None
        if final:
            ed = final.get("event_data", {})
            decision = ed.get("decision")

        return {
            "request_id": request_id,
            "found": True,
            "event_count": len(events),
            "final_decision": decision,
            "dag_integrity": all(e["hash_valid"] for e in events),
            "events": events,
        }

    def get_all_requests(self) -> List[str]:
        """Return all unique request_ids in the DAG, ordered by first seen."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT DISTINCT request_id FROM audit_events ORDER BY MIN(timestamp) ASC"
        )
        rows = cursor.fetchall()
        conn.close()
        return [row[0] for row in rows]

    def tamper_test(self, node_id: str) -> Dict:
        """
        For testing only: modifies a stored event and demonstrates detection.
        Returns the before/after verification result.
        """
        conn = sqlite3.connect(self.db_path)

        before = self.verify_node(node_id)

        # Tamper the event_data field
        conn.execute(
            "UPDATE audit_events SET event_data=json_set(event_data, '$.TAMPERED', 'true') WHERE node_id=?",
            (node_id,)
        )
        conn.commit()
        conn.close()

        after = self.verify_node(node_id)

        return {
            "node_id": node_id,
            "before_tamper_valid": before,
            "after_tamper_valid": after,
            "tamper_detected": (before and not after),
        }

    def trace_provenance(self, request_id: str) -> List[Dict]:
        """
        Retrieves the full provenance lineage (ancestor chain) for any
        provenance records associated with this request_id.
        """
        # 1. Fetch audit events for request_id to find the prov_id
        events = self.trace_request(request_id)
        prov_ids = []
        for e in events:
            if e.get("event_type") == "PROVENANCE_REGISTERED":
                prov_id = e.get("event_data", {}).get("prov_id")
                if prov_id:
                    prov_ids.append(prov_id)
            elif e.get("event_type") == "INTERCEPT_DECISION":
                prov_id = e.get("event_data", {}).get("prov_id")
                if prov_id:
                    prov_ids.append(prov_id)

        # Remove duplicates
        prov_ids = list(set(prov_ids))
        if not prov_ids:
            return []

        # 2. Query provenance database to build the lineage for each prov_id
        import os
        import sqlite3
        import json

        lineage_nodes = []
        visited = set()

        def fetch_prov_node(pid):
            if not os.path.exists(self.provenance_db_path):
                return None
            try:
                conn = sqlite3.connect(self.provenance_db_path)
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM provenance WHERE prov_id=?", (pid,))
                row = cursor.fetchone()
                conn.close()
                if row:
                    return {
                        "prov_id": row[0],
                        "parent_prov_ids": json.loads(row[1]),
                        "source": row[2],
                        "origin": row[3],
                        "agent": row[4],
                        "timestamp": row[5],
                        "data_hash": row[6],
                        "taint_state": row[7],
                        "integrity": row[8],
                        "secrecy": row[9]
                    }
            except Exception:
                pass
            return None

        queue = list(prov_ids)
        while queue:
            curr_id = queue.pop(0)
            if curr_id in visited:
                continue
            visited.add(curr_id)
            node = fetch_prov_node(curr_id)
            if node:
                lineage_nodes.append(node)
                for parent_id in node["parent_prov_ids"]:
                    if parent_id not in visited:
                        queue.append(parent_id)

        # Sort chronologically
        lineage_nodes.sort(key=lambda n: n["timestamp"])
        return lineage_nodes
