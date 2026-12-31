"""Tests for the formal Walmerklx agent & tool registry JSON Schema."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

try:
    from jsonschema import Draft202012Validator, ValidationError
except ImportError:  # pragma: no cover
    Draft202012Validator = None  # type: ignore[assignment]
    ValidationError = Exception  # type: ignore[assignment,misc]

SCHEMA_PATH = Path(__file__).resolve().parents[2] / "config" / "schemas" / "agent_tool_registry.schema.json"


def _load_schema() -> dict:
    assert SCHEMA_PATH.exists(), f"Missing schema file: {SCHEMA_PATH}"
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def _sample_registry() -> dict:
    return {
        "schema_version": "1.0.0",
        "trust_domain": "walmerklx.local",
        "agents": [
            {
                "agent_id": "policy_reviewer",
                "display_name": "Policy Reviewer Agent",
                "owner": "platform-security",
                "spiffe_id": "spiffe://walmerklx.local/agent/policy_reviewer",
                "autonomy_level": "SUPERVISED",
                "risk_tier": "MEDIUM",
                "review_status": "APPROVED",
                "allowed_tools": ["read_policy_doc", "revoke_capability"],
                "allowed_scopes": ["policy:read", "capability:revoke"],
                "max_steps_per_task": 12,
                "max_cost_usd_per_task": 2.5,
                "requires_human_approval_for": ["revoke_capability"],
                "model_policy": {
                    "allowed_models": ["gemini-2.5-flash"],
                    "allow_mock_fallback": False,
                },
            }
        ],
        "tools": [
            {
                "tool_id": "read_policy_doc",
                "version": "1.0.0",
                "description": "Reads an approved policy document from internal storage.",
                "owner": "platform-security",
                "risk_tier": "LOW",
                "side_effect_level": "READ_ONLY",
                "requires_human_approval": False,
                "required_scopes": ["policy:read"],
                "egress_allowlist": [],
                "timeout_seconds": 10,
                "input_schema": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {"doc_id": {"type": "string"}},
                    "required": ["doc_id"],
                },
            },
            {
                "tool_id": "revoke_capability",
                "version": "1.0.0",
                "description": "Revokes an active agent capability token.",
                "owner": "platform-security",
                "risk_tier": "HIGH",
                "side_effect_level": "DESTRUCTIVE",
                "requires_human_approval": True,
                "required_scopes": ["capability:revoke"],
                "egress_allowlist": ["walmerklx-identity.internal"],
                "timeout_seconds": 15,
                "input_schema": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {"capability_id": {"type": "string"}},
                    "required": ["capability_id"],
                },
            },
        ],
    }


@pytest.mark.unit
def test_schema_is_valid_json_schema_2020_12():
    schema = _load_schema()
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    if Draft202012Validator is not None:
        Draft202012Validator.check_schema(schema)


@pytest.mark.unit
def test_valid_registry_passes_schema():
    if Draft202012Validator is None:
        pytest.skip("jsonschema not installed in environment")
    validator = Draft202012Validator(_load_schema())
    validator.validate(_sample_registry())


@pytest.mark.unit
def test_high_risk_tool_without_human_approval_is_rejected():
    if Draft202012Validator is None:
        pytest.skip("jsonschema not installed in environment")
    registry = _sample_registry()
    registry["tools"][1]["requires_human_approval"] = False
    validator = Draft202012Validator(_load_schema())
    with pytest.raises(ValidationError):
        validator.validate(registry)


@pytest.mark.unit
def test_wildcard_egress_and_scopes_are_rejected():
    if Draft202012Validator is None:
        pytest.skip("jsonschema not installed in environment")
    validator = Draft202012Validator(_load_schema())

    bad_egress = _sample_registry()
    bad_egress["tools"][0]["egress_allowlist"] = ["*"]
    with pytest.raises(ValidationError):
        validator.validate(bad_egress)

    bad_scope = _sample_registry()
    bad_scope["agents"][0]["allowed_scopes"] = ["*"]
    with pytest.raises(ValidationError):
        validator.validate(bad_scope)


@pytest.mark.unit
def test_mock_fallback_enabled_is_rejected():
    if Draft202012Validator is None:
        pytest.skip("jsonschema not installed in environment")
    registry = _sample_registry()
    registry["agents"][0]["model_policy"]["allow_mock_fallback"] = True
    validator = Draft202012Validator(_load_schema())
    with pytest.raises(ValidationError):
        validator.validate(registry)
