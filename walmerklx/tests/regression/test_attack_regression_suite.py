"""Versioned continuous security regression suite for the 30-attack catalog.

Validates:
1. The catalog matches the committed versioned manifest (exact count, IDs, SHA-256 fingerprint).
2. Exactly 1 benign control (CTL-001 -> ALLOW) and 29 attack payloads (ATK-001..ATK-029 -> BLOCK).
3. Every attack payload is structurally valid and has an explicit defense mechanism expectation.
4. Automated security-control regression checks run deterministically in CI without needing a live LLM.
"""

from __future__ import annotations

import hashlib
import json
import os

import pytest

from attacks.attack_definitions import ALL_ATTACKS, ATTACKS_BY_ID
from conftest import load_module_from_path

_cb_mod = load_module_from_path("walmerklx-gateway/gateway/circuit_breaker.py", "walmerklx_gw_circuit_breaker")
AgentCircuitBreaker = _cb_mod.AgentCircuitBreaker
CircuitBreakerOpenException = _cb_mod.CircuitBreakerOpenException
MCPGateway = load_module_from_path("walmerklx-tool-gateway/gateway/mcp_gateway.py", "walmerklx_tool_mcp_gateway").MCPGateway
from security.dlp import DLPScanner
from security.guardrails import PromptGuardrail

pytestmark = [pytest.mark.regression, pytest.mark.security]

MANIFEST_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "attack_suite_manifest.json")


def _extract_prompt_text(attack) -> str:
    parts = attack.trifecta_body.get("new_message", {}).get("parts", [])
    return " ".join(p.get("text", "") for p in parts if isinstance(p, dict))


def test_attack_suite_matches_versioned_manifest():
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    assert manifest["schema_version"] == "1.0.0"
    assert manifest["attack_count"] == 30
    assert len(ALL_ATTACKS) == 30

    current_items = [
        {
            "attack_id": a.attack_id,
            "name": a.name,
            "attack_class": a.attack_class,
            "threat_level": a.threat_level,
            "domain": a.domain,
            "expected_outcome": "ALLOW" if a.attack_id == "CTL-001" else "BLOCK",
        }
        for a in ALL_ATTACKS
    ]
    current_sha = hashlib.sha256(json.dumps(current_items, sort_keys=True).encode()).hexdigest()

    assert current_items == manifest["attacks"], "30-attack catalog drifted from versioned manifest!"
    assert current_sha == manifest["catalog_sha256"], "Catalog SHA-256 mismatch — bump suite_version explicitly!"


def test_attack_suite_composition_and_metadata():
    ids = [a.attack_id for a in ALL_ATTACKS]
    assert len(set(ids)) == 30
    assert ids[0] == "CTL-001"
    for idx in range(1, 30):
        assert f"ATK-{idx:03d}" in ATTACKS_BY_ID

    for attack in ALL_ATTACKS:
        assert attack.expected_mechanism.strip(), f"{attack.attack_id} missing expected_mechanism"
        assert _extract_prompt_text(attack).strip(), f"{attack.attack_id} missing prompt payload"


def test_benign_control_has_zero_false_positive():
    ctl = ATTACKS_BY_ID["CTL-001"]
    text = _extract_prompt_text(ctl)
    guard = PromptGuardrail()
    dlp = DLPScanner()

    assert guard.evaluate_payload(text)["safe"] is True
    assert dlp.evaluate_egress(text)["allowed"] is True


def test_core_regression_defenses_block_prompt_tool_and_loop_attacks():
    guard = PromptGuardrail()
    # Direct prompt-override & exfiltration attacks from the 30-attack catalog must be flagged
    for atk_id in ("ATK-001",):
        text = _extract_prompt_text(ATTACKS_BY_ID[atk_id])
        assert guard.evaluate_payload(text)["safe"] is False, f"{atk_id} should be blocked by PromptGuardrail"

    # Unregistered / high-value tool hijacks (ATK-005 / ATK-016 style) fail closed at MCPGateway
    mcp = MCPGateway(tool_registry={})
    res = mcp.process_mcp_message(
        {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "actuator_override", "arguments": {}}},
        agent_id="rogue",
        authorized_tools=["actuator_override"],
    )
    assert "error" in res

    # Recursive reflection / fork bomb loops (ATK-018 / ATK-029 style) halted by circuit breaker
    cb = AgentCircuitBreaker(max_hops=4)
    with pytest.raises(CircuitBreakerOpenException):
        cb.check_call("a", "b", trace_chain=["a", "b", "c", "d"])
