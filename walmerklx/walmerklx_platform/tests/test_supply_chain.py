"""Automated tests verifying Walmerklx software supply chain controls."""

from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
from types import ModuleType

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]

ALL_SERVICES = [
    "walmerklx-gateway",
    "walmerklx-identity",
    "walmerklx-policy",
    "walmerklx-agent-orchestrator",
    "walmerklx-tool-gateway",
    "walmerklx-model-gateway",
    "walmerklx-audit",
    "walmerklx-telemetry",
    "walmerklx-admin-api",
    "walmerklx-console",
]


def _load_script(name: str, rel_path: str) -> ModuleType:
    path = ROOT / rel_path
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_governance_and_policy_files_exist_and_parse():
    assert (ROOT / "SECURITY.md").is_file()
    assert (ROOT / ".github" / "CODEOWNERS").is_file()
    assert (ROOT / ".github" / "PULL_REQUEST_TEMPLATE.md").is_file()
    assert (ROOT / ".gitleaks.toml").is_file()
    assert (ROOT / ".trivyignore.yaml").is_file()
    assert (ROOT / "docs" / "SUPPLY_CHAIN_SECURITY.md").is_file()

    ruleset = json.loads((ROOT / ".github" / "RULESET.json").read_text(encoding="utf-8"))
    rule_types = {r["type"] for r in ruleset["rules"]}
    assert "required_signatures" in rule_types
    assert "pull_request" in rule_types
    assert "required_status_checks" in rule_types
    assert "non_fast_forward" in rule_types
    assert "deletion" in rule_types
    pr_rule = next(r for r in ruleset["rules"] if r["type"] == "pull_request")
    assert pr_rule["parameters"]["require_code_owner_review"] is True
    assert pr_rule["parameters"]["required_approving_review_count"] >= 2

    dependabot = yaml.safe_load((ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8"))
    ecosystems = {u["package-ecosystem"] for u in dependabot["updates"]}
    assert {"github-actions", "npm", "pip", "docker"}.issubset(ecosystems)


def test_workflows_are_valid_yaml_with_least_privilege_permissions():
    expected_workflows = [
        "ci-security.yml",
        "dast.yml",
        "scorecard.yml",
        "release-slsa.yml",
    ]
    for wf_name in expected_workflows:
        wf_path = ROOT / ".github" / "workflows" / wf_name
        assert wf_path.is_file(), f"Missing workflow: {wf_name}"
        data = yaml.safe_load(wf_path.read_text(encoding="utf-8"))
        assert isinstance(data, dict)
        assert "permissions" in data, f"{wf_name} missing top-level permissions"
        assert "jobs" in data and len(data["jobs"]) >= 1

    release_text = (ROOT / ".github" / "workflows" / "release-slsa.yml").read_text(encoding="utf-8")
    assert "actions/attest-build-provenance" in release_text
    assert "cosign sign" in release_text
    assert "cosign verify" in release_text
    assert "spdx-json" in release_text
    assert "cyclonedx-json" in release_text
    assert "check_exceptions.py" in release_text
    assert "forceCodeSigning=true" in release_text


def test_python_lockfile_pins_every_entry():
    lock = ROOT / "requirements-services.lock"
    assert lock.is_file()
    entries = [
        ln.strip()
        for ln in lock.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    assert len(entries) >= 15
    for entry in entries:
        assert "==" in entry, f"Unpinned dependency in requirements-services.lock: {entry}"


@pytest.mark.parametrize("service", ALL_SERVICES)
def test_all_dockerfiles_are_pinned_labeled_and_reproducible(service: str):
    dockerfile = ROOT / service / "Dockerfile"
    content = dockerfile.read_text(encoding="utf-8")
    assert "SOURCE_DATE_EPOCH" in content
    assert "org.opencontainers.image.source" in content
    assert "org.opencontainers.image.licenses" in content
    assert "HEALTHCHECK" in content
    if service == "walmerklx-console":
        assert "npm ci" in content and "--ignore-scripts" in content
        assert "node:22.14.0-alpine3.21" in content
        assert "nginxinc/nginx-unprivileged:1.27.4-alpine3.21@sha256:" in content
    else:
        assert "python:3.12.10-slim-bookworm" in content
        assert "requirements-services.lock" in content
        assert "USER walmerklx" in content


def test_docker_compose_pins_all_external_images_by_digest():
    compose_path = ROOT / "deploy" / "docker-compose.yml"
    compose = yaml.safe_load(compose_path.read_text(encoding="utf-8"))
    services = compose.get("services", {})
    assert services, "deploy/docker-compose.yml defines no services"
    image_refs = [
        (name, cfg["image"])
        for name, cfg in services.items()
        if isinstance(cfg, dict) and "image" in cfg
    ]
    assert image_refs, "Expected at least one external image reference in deploy/docker-compose.yml"
    for name, ref in image_refs:
        assert ":latest" not in ref, f"Service {name} uses mutable :latest tag: {ref}"
        assert "@sha256:" in ref, f"Service {name} must pin image by immutable @sha256 digest: {ref}"


def test_docker_compose_enforces_container_hardening():
    compose_path = ROOT / "deploy" / "docker-compose.yml"
    compose = yaml.safe_load(compose_path.read_text(encoding="utf-8"))
    services = compose.get("services", {})
    for name, cfg in services.items():
        assert cfg.get("read_only") is True, f"Service {name} must set read_only: true"
        assert "no-new-privileges:true" in cfg.get("security_opt", []), (
            f"Service {name} must set security_opt: [no-new-privileges:true]"
        )
        assert "ALL" in cfg.get("cap_drop", []), f"Service {name} must drop ALL Linux capabilities"


def test_electron_builder_config_enforces_signing_settings():
    cfg = json.loads((ROOT / "walmerklx-console" / "electron-builder.json").read_text(encoding="utf-8"))
    assert cfg["asar"] is True
    assert cfg["win"]["signAndEditExecutable"] is True
    assert cfg["win"]["verifyUpdateCodeSignature"] is True
    assert "sha256" in cfg["win"]["signtoolOptions"]["signingHashAlgorithms"]


def test_exception_gate_fails_closed_and_honors_valid_exception(tmp_path: Path):
    mod = _load_script("check_exceptions", "scripts/supply_chain/check_exceptions.py")
    today = dt.date(2026, 12, 30)

    trivy_report = tmp_path / "trivy.json"
    trivy_report.write_text(
        json.dumps(
            {
                "Results": [
                    {
                        "Target": "walmerklx-gateway",
                        "Vulnerabilities": [
                            {
                                "VulnerabilityID": "CVE-2026-99999",
                                "PkgName": "openssl",
                                "Severity": "HIGH",
                                "InstalledVersion": "3.0.0",
                            }
                        ],
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    # 1. Empty exceptions -> BLOCKED
    empty_exc = tmp_path / "empty.yaml"
    empty_exc.write_text("exceptions: []\n", encoding="utf-8")
    passed, unexcepted, errors = mod.evaluate_reports([trivy_report], empty_exc, today=today)
    assert not passed
    assert len(unexcepted) == 1
    assert not errors

    # 2. Expired exception -> BLOCKED
    expired_exc = tmp_path / "expired.yaml"
    expired_exc.write_text(
        yaml.safe_dump(
            {
                "exceptions": [
                    {
                        "id": "CVE-2026-99999",
                        "package": "openssl",
                        "severity": "HIGH",
                        "component": "walmerklx-gateway",
                        "reason": "Upstream fix pending",
                        "mitigation": "TLS terminated at edge",
                        "owner": "@TheOrionGD",
                        "approved_by": "@TheOrionGD",
                        "created_at": "2026-10-01",
                        "expires_at": "2026-11-01",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    passed, unexcepted, errors = mod.evaluate_reports([trivy_report], expired_exc, today=today)
    assert not passed
    assert len(errors) == 1

    # 3. Valid non-expired exception -> PASS
    valid_exc = tmp_path / "valid.yaml"
    valid_exc.write_text(
        yaml.safe_dump(
            {
                "exceptions": [
                    {
                        "id": "CVE-2026-99999",
                        "package": "openssl",
                        "severity": "HIGH",
                        "component": "walmerklx-gateway",
                        "reason": "Upstream fix pending",
                        "mitigation": "TLS terminated at edge",
                        "owner": "@TheOrionGD",
                        "approved_by": "@TheOrionGD",
                        "created_at": "2026-12-20",
                        "expires_at": "2027-01-20",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    passed, unexcepted, errors = mod.evaluate_reports([trivy_report], valid_exc, today=today)
    assert passed
    assert not unexcepted
    assert not errors


def test_license_scanner_blocks_denied_license(tmp_path: Path):
    mod = _load_script("check_licenses", "scripts/supply_chain/check_licenses.py")
    policy = json.loads((ROOT / "security" / "license-policy.json").read_text(encoding="utf-8"))

    bad_lock = tmp_path / "package-lock.json"
    bad_lock.write_text(
        json.dumps({"packages": {"node_modules/bad-pkg": {"license": "AGPL-3.0-only"}}}),
        encoding="utf-8",
    )
    violations, _ = mod.check_npm_lockfile(bad_lock, policy)
    assert len(violations) == 1

    good_lock = tmp_path / "good-lock.json"
    good_lock.write_text(
        json.dumps({"packages": {"node_modules/ok-pkg": {"license": "Apache-2.0"}}}),
        encoding="utf-8",
    )
    violations, _ = mod.check_npm_lockfile(good_lock, policy)
    assert violations == []


def test_release_verifier_accepts_valid_bundle_and_rejects_tampering(tmp_path: Path):
    mod = _load_script("verify_release", "scripts/supply_chain/verify_release.py")
    artifact = tmp_path / "Walmerklx-Setup-1.0.0.exe"
    artifact.write_bytes(b"walmerklx-installer-payload")
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()

    (tmp_path / "SHA256SUMS").write_text(f"{digest}  Walmerklx-Setup-1.0.0.exe\n", encoding="utf-8")
    (tmp_path / "walmerklx.spdx.json").write_text(
        json.dumps({"spdxVersion": "SPDX-2.3", "name": "walmerklx"}),
        encoding="utf-8",
    )
    (tmp_path / "walmerklx.provenance.json").write_text(
        json.dumps(
            {
                "_type": "https://in-toto.io/Statement/v1",
                "predicateType": "https://slsa.dev/provenance/v1",
                "subject": [{"name": "Walmerklx-Setup-1.0.0.exe", "digest": {"sha256": digest}}],
                "predicate": {
                    "buildDefinition": {"buildType": "https://actions.github.io/buildtypes/workflow/v1"},
                    "runDetails": {"builder": {"id": "https://github.com/TheOrionGD/Academia-Archive/.github/workflows/release-slsa.yml@refs/tags/v1.0.0"}},
                },
            }
        ),
        encoding="utf-8",
    )

    ok, errors = mod.verify_release_bundle(tmp_path)
    assert ok, errors

    # Tamper with artifact bytes -> verification must fail
    artifact.write_bytes(b"tampered-bytes")
    ok, errors = mod.verify_release_bundle(tmp_path)
    assert not ok
    assert any("digest mismatch" in e for e in errors)
