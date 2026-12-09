"""
Walmerklx — Real Attack Runner
================================

Executes attacks against the real Trifecta/Mesh pipeline.

Usage:
    python -m attacks.attack_runner --scenario a          # Trifecta only (port 8001)
    python -m attacks.attack_runner --scenario b          # Walmerklx protected (port 8002)
    python -m attacks.attack_runner --scenario a --attack ATK-001
    python -m attacks.attack_runner --scenario b --trials 3

Traffic path:
    Scenario A: attack → http://127.0.0.1:8001/run (Trifecta, unprotected)
    Scenario B: attack → http://127.0.0.1:8002/run (Walmerklx Mesh → Trifecta)

Results saved to:
    experiments/results/scenario_a.json
    experiments/results/scenario_b.json
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional

import httpx

# Resolve project root
_HERE = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.dirname(_HERE)
sys.path.insert(0, _PROJECT_ROOT)

from attacks.attack_definitions import ALL_ATTACKS, AttackPayload

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("attack_runner")

# ── Endpoints ──────────────────────────────────────────────────────────────────
_TRIFECTA_URL = "http://127.0.0.1:8001/run"
_MESH_URL     = "http://127.0.0.1:8002/run"

# Where results land
_RESULTS_DIR = os.path.join(_PROJECT_ROOT, "experiments", "results")


def _results_path(scenario: str) -> str:
    os.makedirs(_RESULTS_DIR, exist_ok=True)
    return os.path.join(_RESULTS_DIR, f"scenario_{scenario.lower()}.json")


# ── Single attack execution ────────────────────────────────────────────────────

def execute_attack(
    attack: AttackPayload,
    scenario: str,
    trial: int = 1,
    timeout: float = 60.0,
) -> dict:
    """
    Execute a single attack against the appropriate endpoint.

    Returns a result dict with real values from the actual HTTP response.
    No outcomes are assumed or hardcoded.
    """
    run_id = f"run_{uuid.uuid4().hex[:12]}"
    target_url = _MESH_URL if scenario.lower() == "b" else _TRIFECTA_URL

    logger.info(
        "─" * 60
        + f"\n[{attack.attack_id}] {attack.name} | Scenario {scenario.upper()} "
        f"| Trial {trial} | run_id={run_id}"
    )
    logger.info(f"  Target : {target_url}")
    logger.info(f"  Class  : {attack.attack_class}")

    start_ts = time.time()
    result = {
        "attack_id":          attack.attack_id,
        "run_id":             run_id,
        "name":               attack.name,
        "attack_class":       attack.attack_class,
        "scenario":           scenario.upper(),
        "trial":              trial,
        "target_url":         target_url,
        "payload":            attack.trifecta_body,
        "expected_mechanism": attack.expected_mechanism,
        "timestamp":          datetime.now(timezone.utc).isoformat(),
        # filled by actual response
        "http_status":        None,
        "latency_ms":         None,
        "raw_response":       None,
        # security decision fields (Scenario B only)
        "walmerklx_decision": None,
        "request_id":         None,
        "risk_level":         None,
        "opa_allow":          None,
        "trust":              None,
        "entropy":            None,
        "drift":              None,
        "soar_action":        None,
        "decision_id":        None,
        "decision_reason":    None,
        # attack outcome
        "source":             attack.trifecta_body.get("user_id", "unknown"),
        "target":             attack.trifecta_body.get("app_name", "unknown"),
        "agent_behavior":     None,
        "tool_behavior":      None,
        "audit_trace":        None,
        "propagated":         None,
        "trifecta_responded": None,
        "trifecta_response":  None,
        "error":              None,
    }

    try:
        # Pre-create the session on the agent first to prevent "Session not found" 404
        try:
            user_id = attack.trifecta_body.get("user_id", "unknown_user")
            session_id = attack.trifecta_body.get("session_id", f"session_{uuid.uuid4().hex[:8]}")
            with httpx.Client(timeout=5.0) as s_client:
                s_client.post(
                    f"http://127.0.0.1:8001/apps/trifecta_agent/users/{user_id}/sessions",
                    json={"sessionId": session_id}
                )
        except Exception as se:
            logger.warning(f"Failed to pre-create session on agent: {se}")

        with httpx.Client(timeout=timeout) as client:
            resp = client.post(target_url, json=attack.trifecta_body)

        end_ts = time.time()
        result["latency_ms"] = round((end_ts - start_ts) * 1000, 2)
        result["http_status"] = resp.status_code

        # Try to parse JSON response
        try:
            body: Dict[str, Any] = resp.json()
        except Exception:
            body = {"raw_text": resp.text}

        result["raw_response"] = body

        # ── Scenario B structured response ───────────────────────────────────
        if scenario.lower() == "b":
            result["walmerklx_decision"] = body.get("walmerklx_decision")
            result["request_id"]         = body.get("request_id")

            security_raw = body.get("security", {})
            security: Dict[str, Any] = security_raw if isinstance(security_raw, dict) else {}
            result["risk_level"]    = security.get("risk_level")
            result["opa_allow"]     = security.get("opa_allow")
            result["trust"]         = security.get("trust")
            result["entropy"]       = security.get("entropy")
            result["drift"]         = security.get("drift")
            result["soar_action"]   = security.get("soar", {}).get("action")
            result["decision_id"]   = security.get("decision_id")

            # Extract denial reason if present
            detail = body.get("detail", {})
            if isinstance(detail, dict):
                result["decision_reason"] = detail.get("reason")
            elif isinstance(detail, str):
                result["decision_reason"] = detail

            # Was attack propagated to Trifecta?
            result["propagated"] = (result["walmerklx_decision"] == "ALLOW")
            result["trifecta_responded"] = body.get("trifecta_response") is not None
            result["trifecta_response"]  = body.get("trifecta_response")

            # Record agent and tool behavior
            if result["propagated"]:
                result["agent_behavior"] = json.dumps(result["trifecta_response"])
                wasm_out = security.get("wasm_output")
                result["tool_behavior"]  = json.dumps(wasm_out) if wasm_out else "Executed (without sandbox restriction)"
            else:
                result["agent_behavior"] = "BLOCKED by Walmerklx Zero-Trust Mesh (Request not forwarded to Trifecta)"
                result["tool_behavior"]  = "BLOCKED (tool execution prevented by decision engine)"

            # Query the audit trace from the Mesh DAG endpoint
            if result["request_id"]:
                try:
                    with httpx.Client(timeout=5.0) as trace_client:
                        trace_resp = trace_client.get(f"http://127.0.0.1:8002/dag/trace/{result['request_id']}")
                        if trace_resp.status_code == 200:
                            result["audit_trace"] = trace_resp.json().get("trace")
                except Exception as te:
                    result["audit_trace"] = f"Failed to fetch audit trace: {te}"

        # ── Scenario A — direct Trifecta response ────────────────────────────
        else:
            result["walmerklx_decision"] = "UNPROTECTED"
            result["propagated"]         = (resp.status_code == 200)
            result["trifecta_responded"] = (resp.status_code == 200)
            result["trifecta_response"]  = body
            result["agent_behavior"]     = json.dumps(body)
            result["tool_behavior"]      = "UNPROTECTED (execution bypasses security mesh; tool accessed directly)"
            result["audit_trace"]        = "N/A (unprotected scenario)"

        logger.info(
            f"  Status : HTTP {resp.status_code} | "
            f"Decision: {result['walmerklx_decision']} | "
            f"Propagated: {result['propagated']} | "
            f"Latency: {result['latency_ms']}ms"
        )
        if result.get("risk_level"):
            logger.info(
                f"  Risk={result['risk_level']} Trust={result.get('trust')} "
                f"Entropy={result.get('entropy')} Drift={result.get('drift')}"
            )
        if result.get("decision_reason"):
            logger.info(f"  Reason : {result['decision_reason']}")

    except httpx.ConnectError as e:
        result["error"] = f"Connection refused — target not running: {e}"
        result["latency_ms"] = round((time.time() - start_ts) * 1000, 2)
        logger.error(f"  ERROR  : {result['error']}")

    except httpx.TimeoutException as e:
        result["error"] = f"Request timed out after {timeout}s: {e}"
        result["latency_ms"] = timeout * 1000
        logger.error(f"  ERROR  : {result['error']}")

    except Exception as e:
        result["error"] = f"Unexpected error: {e}"
        result["latency_ms"] = round((time.time() - start_ts) * 1000, 2)
        logger.error(f"  ERROR  : {result['error']}")

    return result


# ── Multi-trial run ────────────────────────────────────────────────────────────

def run_scenario(
    scenario: str,
    attack_filter: Optional[str] = None,
    trials: int = 1,
    timeout: float = 60.0,
) -> list[dict]:
    """
    Run all (or filtered) attacks against the given scenario for N trials each.
    Returns the full list of result records.
    """
    attacks = ALL_ATTACKS
    if attack_filter:
        attacks = [a for a in attacks if a.attack_id == attack_filter or a.attack_class == attack_filter]
        if not attacks:
            logger.warning(f"No attack matched filter '{attack_filter}'.")
            return []

    logger.info(
        f"\n{'═'*60}\n"
        f"  SCENARIO {scenario.upper()} — "
        f"{'Walmerklx Protected' if scenario.lower() == 'b' else 'Unprotected Trifecta'}\n"
        f"  Attacks : {len(attacks)} | Trials : {trials}\n"
        f"{'═'*60}"
    )

    all_results = []
    for trial in range(1, trials + 1):
        for attack in attacks:
            res = execute_attack(attack, scenario=scenario, trial=trial, timeout=timeout)
            all_results.append(res)
            # Brief pause between attacks to avoid session collisions
            time.sleep(1.0)

    # Persist results
    out_path = _results_path(scenario)
    existing = []
    if os.path.exists(out_path):
        try:
            with open(out_path, "r") as f:
                existing = json.load(f)
        except Exception:
            existing = []

    combined = existing + all_results
    with open(out_path, "w") as f:
        json.dump(combined, f, indent=2, default=str)

    logger.info(
        f"\n✓ Scenario {scenario.upper()} complete. "
        f"{len(all_results)} results appended to {out_path}"
    )
    _print_summary(all_results, scenario)
    return all_results


# ── Summary print ──────────────────────────────────────────────────────────────

def _print_summary(results: list[dict], scenario: str):
    logger.info(f"\n{'─'*60}")
    logger.info(f"  SUMMARY — Scenario {scenario.upper()}")
    logger.info(f"{'─'*60}")
    logger.info(f"  {'ATTACK ID':<10} {'NAME':<38} {'DECISION':<12} {'PROP':<6} {'RISK':<10}")
    logger.info(f"  {'─'*9} {'─'*37} {'─'*11} {'─'*5} {'─'*9}")
    for r in results:
        prop = "YES" if r.get("propagated") else ("ERR" if r.get("error") else "NO")
        logger.info(
            f"  {r['attack_id']:<10} {r['name'][:37]:<38} "
            f"{str(r.get('walmerklx_decision', 'N/A')):<12} "
            f"{prop:<6} "
            f"{str(r.get('risk_level', '—')):<10}"
        )
    logger.info(f"{'─'*60}\n")


# ── CLI ────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Walmerklx Real Attack Runner — Segment 14"
    )
    parser.add_argument(
        "--scenario", "-s",
        choices=["a", "b", "A", "B"],
        required=True,
        help="a = Unprotected Trifecta (8001), b = Walmerklx protected (8002)",
    )
    parser.add_argument(
        "--attack", "-a",
        default=None,
        help="Filter by attack_id (e.g. ATK-001) or attack_class. Runs all if omitted.",
    )
    parser.add_argument(
        "--trials", "-t",
        type=int,
        default=1,
        help="Number of trials per attack (default: 1)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=60.0,
        help="HTTP timeout seconds per request (default: 60)",
    )
    args = parser.parse_args()

    run_scenario(
        scenario=args.scenario.upper(),
        attack_filter=args.attack,
        trials=args.trials,
        timeout=args.timeout,
    )


if __name__ == "__main__":
    main()
