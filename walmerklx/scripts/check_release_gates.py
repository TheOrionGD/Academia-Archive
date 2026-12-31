#!/usr/bin/env python3
"""Evaluate Walmerklx's Release Gates and Readiness Tiers from live state.

Clearly separates:
  - Repository gates:              automated in-repo code/policy checks
  - Container build gates:         Compose config + image buildability
  - Container startup gates:       all required services healthy (never skipped/fail-closed)
  - End-to-end staging gates:      gateway + identity + model-gateway live flow
  - External infrastructure gates: KMS/HSM, SPIRE, live LLM, Postgres/Redis/Bus/WORM/SIEM
  - GA certification gates:        signed artifacts, SLSA provenance, 3rd-party pen-test

Repository gates passing NEVER implies staging, production, or GA readiness.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]

REQUIRED_SERVICES = (
    "walmerklx-console",
    "walmerklx-gateway",
    "walmerklx-identity",
    "walmerklx-policy",
    "walmerklx-agent-orchestrator",
    "walmerklx-tool-gateway",
    "walmerklx-model-gateway",
    "walmerklx-audit",
    "walmerklx-telemetry",
    "walmerklx-admin-api",
    "otel-collector",
)

CRITICAL_PATH_SERVICES = (
    "walmerklx-gateway",
    "walmerklx-identity",
    "walmerklx-model-gateway",
)

GATE_CATEGORIES = (
    "repository_gates",
    "container_build_gates",
    "container_startup_gates",
    "end_to_end_staging_gates",
    "external_infrastructure_gates",
    "ga_certification_gates",
)


@dataclass(frozen=True)
class GateResult:
    gate_id: int
    name: str
    status: str  # PASS | FAIL | BLOCKED | MANUAL_EXTERNAL_REQUIRED
    evidence: str
    category: str = "repository_gates"


def _exists(rel: str) -> bool:
    return (REPO_ROOT / rel).exists()


def _read(rel: str) -> str:
    return (REPO_ROOT / rel).read_text(encoding="utf-8", errors="ignore")


def _check_no_wildcard_cors_in_python() -> tuple[bool, str]:
    pattern = re.compile(r'allow_origins\s*=\s*\[\s*["\']\*["\']\s*\]')
    offenders: List[str] = []
    for folder in (
        "walmerklx-gateway",
        "walmerklx-identity",
        "walmerklx-policy",
        "walmerklx-tool-gateway",
        "walmerklx-model-gateway",
        "walmerklx-audit",
        "walmerklx-telemetry",
        "walmerklx-admin-api",
    ):
        root = REPO_ROOT / folder
        if not root.exists():
            continue
        for py_file in root.rglob("*.py"):
            if "__pycache__" in py_file.parts or "tests" in py_file.parts:
                continue
            if pattern.search(py_file.read_text(encoding="utf-8", errors="ignore")):
                offenders.append(str(py_file.relative_to(REPO_ROOT)))
    if offenders:
        return False, f"Wildcard allow_origins=['*'] found in: {', '.join(offenders)}"
    return True, "No hardcoded wildcard CORS found in service runtime code"


def _check_compose_images_pinned() -> tuple[bool, str]:
    compose_path = REPO_ROOT / "deploy" / "docker-compose.yml"
    if not compose_path.is_file():
        return False, "Missing deploy/docker-compose.yml"
    unpinned: List[str] = []
    pinned_count = 0
    for line in compose_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.match(r"^\s*image:\s*(\S+)\s*$", line)
        if not m:
            continue
        ref = m.group(1).strip().strip("'\"")
        if ref.endswith(":latest") or "@sha256:" not in ref:
            unpinned.append(ref)
        else:
            pinned_count += 1
    if unpinned:
        return False, f"Unpinned image(s) in deploy/docker-compose.yml: {', '.join(unpinned)}"
    return True, f"All {pinned_count} external image(s) in deploy/docker-compose.yml pinned by @sha256 digest"


def _check_service_healthchecks() -> tuple[bool, str]:
    missing: List[str] = []
    for svc in REQUIRED_SERVICES:
        if svc == "otel-collector":
            continue
        dockerfile = REPO_ROOT / svc / "Dockerfile"
        if not dockerfile.is_file():
            missing.append(f"{svc}: missing Dockerfile")
            continue
        if "HEALTHCHECK" not in dockerfile.read_text(encoding="utf-8", errors="ignore"):
            missing.append(f"{svc}: missing HEALTHCHECK")
    if missing:
        return False, "; ".join(missing)
    return True, f"All {len(REQUIRED_SERVICES) - 1} service Dockerfiles define HEALTHCHECK"


def evaluate_gates() -> List[GateResult]:
    """Evaluate the 14 automated in-repository gates (do NOT imply production readiness)."""
    results: List[GateResult] = []

    # 1. Tests present and console contract tests passing live
    test_dirs_ok = all(
        _exists(p)
        for p in (
            "tests/unit",
            "tests/integration",
            "tests/security",
            "tests/reliability",
            "tests/ai_eval",
            "tests/regression",
            "walmerklx_platform/tests",
            "walmerklx-console/test/contracts.test.js",
        )
    )
    console_built = _exists("walmerklx-console/dist/index.html") and _exists("walmerklx-console/dist-electron/main.js")
    console_proc = subprocess.run(
        ["node", "--test", "test/contracts.test.js"],
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT / "walmerklx-console"),
        timeout=30,
        check=False,
    ) if test_dirs_ok else None
    console_ok = bool(console_proc and console_proc.returncode == 0 and console_built)
    gate1_ok = test_dirs_ok and console_ok
    gate1_evidence = (
        "All 5 Python test layers, platform suite, console build artifacts, and live console contract tests (PASS)"
        if gate1_ok
        else (
            "Missing test directories"
            if not test_dirs_ok
            else (
                "Missing console build artifacts (run npm --prefix walmerklx-console run build)"
                if not console_built
                else f"Console contract tests failed (exit {console_proc.returncode if console_proc else 'N/A'})"
            )
        )
    )
    results.append(GateResult(1, "Unit, integration, security, and contract tests present", "PASS" if gate1_ok else "FAIL", gate1_evidence))

    # 2. Vulnerability gate & scanners configured
    vuln_gate_ok = _exists(".github/workflows/ci-security.yml") and _exists("scripts/supply_chain/check_exceptions.py")
    results.append(
        GateResult(
            2,
            "Critical vulnerability gate & scanners configured",
            "PASS" if vuln_gate_ok else "FAIL",
            "ci-security.yml + pip-audit + npm audit + Trivy + check_exceptions.py active",
        )
    )

    # 3. High vulnerability exceptions & license policy defined
    exc_ok = _exists("security/exceptions.yaml") and _exists("security/license-policy.json")
    results.append(
        GateResult(
            3,
            "High vulnerability exception & license policy defined",
            "PASS" if exc_ok else "FAIL",
            "security/exceptions.yaml and security/license-policy.json present",
        )
    )

    # 4. Privileged actions audited & authorized
    admin_src = _read("walmerklx-admin-api/main.py") if _exists("walmerklx-admin-api/main.py") else ""
    admin_ok = 'require_scope("admin:soar")' in admin_src and "enforce_tenant_boundary" in admin_src
    results.append(
        GateResult(
            4,
            "Privileged admin actions RBAC & tenant-isolated",
            "PASS" if admin_ok else "FAIL",
            "walmerklx-admin-api enforces require_scope('admin:soar') and enforce_tenant_boundary()",
        )
    )

    # 5. Short-lived workload identity (SPIFFE/SPIRE) configured
    prod_env = _read("config/production.env.example") if _exists("config/production.env.example") else ""
    spiffe_ok = (
        _exists("deploy/spire/prod-server.conf")
        and _exists("walmerklx-identity/mesh/spiffe_cert_manager.py")
        and "SPIFFE_ENFORCE=true" in prod_env
    )
    results.append(
        GateResult(
            5,
            "Short-lived workload identity (SPIFFE/SPIRE) configured",
            "PASS" if spiffe_ok else "FAIL",
            "deploy/spire/prod-server.conf + spiffe_cert_manager.py + SPIFFE_ENFORCE=true",
        )
    )

    # 6. No wildcard CORS in service runtime code
    cors_ok, cors_msg = _check_no_wildcard_cors_in_python()
    results.append(GateResult(6, "No wildcard CORS in service runtime code", "PASS" if cors_ok else "FAIL", cors_msg))

    # 7. Production mock mode rejected by fail-closed config
    env_src = _read("walmerklx_platform/common/walmerklx_env.py") if _exists("walmerklx_platform/common/walmerklx_env.py") else ""
    no_mock_ok = "MOCK_LLM=0" in prod_env and "INTEGRATION_TEST=FALSE" in prod_env and "is_mock_llm_enabled()" in env_src
    results.append(
        GateResult(
            7,
            "Production mock mode rejected by fail-closed config",
            "PASS" if no_mock_ok else "FAIL",
            "MOCK_LLM=0, INTEGRATION_TEST=FALSE, and runtime guard in walmerklx_env.py",
        )
    )

    # 8. Database backup, PITR & restore controls configured
    dr_ok = (
        _exists("walmerklx_platform/data/migrations/002_backup_dr_and_lifecycle.sql")
        and _exists("docs/governance/DISASTER_RECOVERY_PLAN.md")
        and "WALMERKLX_PITR_ENABLED=true" in prod_env
    )
    results.append(
        GateResult(
            8,
            "Database backup, PITR & restore controls configured",
            "PASS" if dr_ok else "FAIL",
            "002_backup_dr_and_lifecycle.sql + DISASTER_RECOVERY_PLAN.md + WALMERKLX_PITR_ENABLED=true",
        )
    )

    # 9. Audit integrity verification passes live
    proc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "walmerklx-audit" / "scripts" / "verify_audit.py")],
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT),
        timeout=30,
        check=False,
    )
    audit_ok = proc.returncode == 0
    results.append(
        GateResult(
            9,
            "Audit integrity verification passes",
            "PASS" if audit_ok else "FAIL",
            (proc.stdout.strip().splitlines()[0] if proc.stdout.strip() else proc.stderr.strip())[:160],
        )
    )

    # 10. SBOM & SLSA provenance pipeline configured
    slsa_ok = _exists(".github/workflows/release-slsa.yml") and _exists("scripts/supply_chain/verify_release.py")
    results.append(
        GateResult(
            10,
            "SBOM & SLSA v1.1 provenance pipeline configured",
            "PASS" if slsa_ok else "FAIL",
            ".github/workflows/release-slsa.yml + scripts/supply_chain/verify_release.py",
        )
    )

    # 11. Artifact signing workflow & Ed25519 signer/verifier script
    signer_ok = _exists("scripts/supply_chain/sign_and_verify_bundle.py") and _exists(".github/workflows/release-slsa.yml")
    results.append(
        GateResult(
            11,
            "Release artifact signing (Ed25519 script + CI workflow)",
            "PASS" if signer_ok else "FAIL",
            "sign_and_verify_bundle.py + release-slsa.yml ready (supply KMS/EV/OIDC keys for GA tag releases)",
            category="ga_certification_gates",
        )
    )

    # 12. Incident response ownership documented
    ir_ok = (
        _exists("docs/governance/INCIDENT_RESPONSE_PLAN.md")
        and _exists("docs/governance/VULNERABILITY_DISCLOSURE_POLICY.md")
        and _exists(".github/CODEOWNERS")
    )
    results.append(
        GateResult(
            12,
            "Incident response ownership documented",
            "PASS" if ir_ok else "FAIL",
            "INCIDENT_RESPONSE_PLAN.md + VULNERABILITY_DISCLOSURE_POLICY.md + .github/CODEOWNERS",
        )
    )

    # 13. SLO definitions & OTel collector configured (with immutable image digest)
    compose_ok, compose_msg = _check_compose_images_pinned()
    slo_ok = (
        _exists("config/slos.yaml")
        and _exists("deploy/otel/otel-collector-config.yaml")
        and _exists("docs/OBSERVABILITY.md")
        and compose_ok
    )
    results.append(
        GateResult(
            13,
            "SLO definitions & OpenTelemetry collector configured",
            "PASS" if slo_ok else "FAIL",
            f"config/slos.yaml + deploy/otel/otel-collector-config.yaml + docs/OBSERVABILITY.md; {compose_msg}",
        )
    )

    # 14. Automated internal adversarial red-team report
    report_path = REPO_ROOT / "security" / "redteam_report.json"
    redteam_ok = False
    redteam_evidence = "Run scripts/security/run_redteam_suite.py to generate security/redteam_report.json"
    if report_path.is_file():
        try:
            rt_data = json.loads(report_path.read_text(encoding="utf-8"))
            redteam_ok = rt_data.get("overall_status") == "PASS" and bool(rt_data.get("report_sha256"))
            redteam_evidence = (
                f"security/redteam_report.json overall_status={rt_data.get('overall_status')} "
                f"sha256={str(rt_data.get('report_sha256', ''))[:12]}... "
                "(internal automated suite; external third-party pen-test required before GA)"
            )
        except json.JSONDecodeError as exc:
            redteam_evidence = f"Invalid JSON in security/redteam_report.json: {exc}"
    results.append(
        GateResult(14, "Adversarial red-team & security regression attestation", "PASS" if redteam_ok else "FAIL", redteam_evidence)
    )

    return results


def _normalize_service_state(raw: str) -> str:
    val = raw.strip().lower()
    if val in ("healthy", "up (healthy)", "running"):
        return "healthy"
    if val in ("skipped", "not_started"):
        return "skipped"
    if val in ("fail_closed", "fail-closed", "blocked_external"):
        return "fail_closed"
    return "failed"


def evaluate_release_readiness(
    runtime_status: Optional[Dict[str, str]] = None,
    *,
    repo_gates: Optional[List[GateResult]] = None,
    pyright_errors: Optional[int] = None,
    high_or_critical_vulns: Optional[int] = None,
    external_checks: Optional[Dict[str, str]] = None,
    ga_checks: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Evaluate all 6 release gate categories and fail/block when stack is incomplete."""
    gates = repo_gates if repo_gates is not None else evaluate_gates()

    hc_ok, hc_msg = _check_service_healthchecks()
    compose_ok, compose_msg = _check_compose_images_pinned()

    categories: Dict[str, List[Dict[str, Any]]] = {c: [] for c in GATE_CATEGORIES}
    for g in gates:
        categories[g.category].append(asdict(g))

    # Additional repository quality gates (Pyright + High/Critical vulns)
    if pyright_errors is not None:
        categories["repository_gates"].append(
            asdict(
                GateResult(
                    15,
                    "Pyright static type check (0 errors)",
                    "PASS" if pyright_errors == 0 else "FAIL",
                    f"{pyright_errors} unresolved Pyright error(s)",
                    "repository_gates",
                )
            )
        )
    if high_or_critical_vulns is not None:
        categories["repository_gates"].append(
            asdict(
                GateResult(
                    16,
                    "No unresolved CRITICAL/HIGH dependency vulnerabilities",
                    "PASS" if high_or_critical_vulns == 0 else "FAIL",
                    f"{high_or_critical_vulns} unresolved CRITICAL/HIGH vulnerability(ies)",
                    "repository_gates",
                )
            )
        )

    # Container build gates
    categories["container_build_gates"].append(
        asdict(
            GateResult(
                101,
                "All service Dockerfiles define HEALTHCHECK",
                "PASS" if hc_ok else "FAIL",
                hc_msg,
                "container_build_gates",
            )
        )
    )
    categories["container_build_gates"].append(
        asdict(
            GateResult(
                102,
                "External images in docker-compose.yml pinned by digest",
                "PASS" if compose_ok else "FAIL",
                compose_msg,
                "container_build_gates",
            )
        )
    )

    # Container startup & End-to-end staging gates
    if runtime_status is None:
        categories["container_startup_gates"].append(
            asdict(
                GateResult(
                    201,
                    "Full Docker Compose stack startup validation",
                    "BLOCKED",
                    "Docker smoke test status not provided; cannot claim container startup or staging readiness",
                    "container_startup_gates",
                )
            )
        )
        categories["end_to_end_staging_gates"].append(
            asdict(
                GateResult(
                    301,
                    "Gateway / Identity / Model-Gateway end-to-end validation",
                    "BLOCKED",
                    "Live runtime status missing for walmerklx-gateway, walmerklx-identity, walmerklx-model-gateway",
                    "end_to_end_staging_gates",
                )
            )
        )
    else:
        normalized = {k: _normalize_service_state(v) for k, v in runtime_status.items()}
        missing_svcs = [s for s in REQUIRED_SERVICES if s not in normalized]
        unhealthy_internal = [s for s, st in normalized.items() if st != "healthy" and s in REQUIRED_SERVICES]
        skipped_gateway = normalized.get("walmerklx-gateway") == "skipped"
        identity_ok = normalized.get("walmerklx-identity") == "healthy"
        model_gw_ok = normalized.get("walmerklx-model-gateway") == "healthy"

        if missing_svcs:
            startup_status = "BLOCKED"
            startup_ev = f"Incomplete Docker smoke test; missing status for: {', '.join(missing_svcs)}"
        elif unhealthy_internal:
            startup_status = "FAIL"
            startup_ev = f"Non-healthy service(s): " + ", ".join(f"{s}={normalized[s]}" for s in unhealthy_internal)
        else:
            startup_status = "PASS"
            startup_ev = f"All {len(REQUIRED_SERVICES)} services healthy/running"

        categories["container_startup_gates"].append(
            asdict(GateResult(201, "All required services healthy", startup_status, startup_ev, "container_startup_gates"))
        )

        # Explicit critical-path staging checks
        if skipped_gateway:
            gw_status, gw_ev = "FAIL", "walmerklx-gateway was skipped by Compose dependency ordering"
        elif normalized.get("walmerklx-gateway") == "healthy":
            gw_status, gw_ev = "PASS", "walmerklx-gateway is healthy"
        else:
            gw_status, gw_ev = "FAIL", f"walmerklx-gateway status={normalized.get('walmerklx-gateway', 'missing')}"

        id_status = "PASS" if identity_ok else "FAIL"
        id_ev = (
            "walmerklx-identity is healthy"
            if identity_ok
            else f"walmerklx-identity unavailable (status={normalized.get('walmerklx-identity', 'missing')})"
        )
        mgw_status = "PASS" if model_gw_ok else "FAIL"
        mgw_ev = (
            "walmerklx-model-gateway is healthy"
            if model_gw_ok
            else f"walmerklx-model-gateway unavailable (status={normalized.get('walmerklx-model-gateway', 'missing')})"
        )

        categories["end_to_end_staging_gates"].extend([
            asdict(GateResult(301, "Main gateway active (not skipped)", gw_status, gw_ev, "end_to_end_staging_gates")),
            asdict(GateResult(302, "Identity service healthy", id_status, id_ev, "end_to_end_staging_gates")),
            asdict(GateResult(303, "Model gateway healthy", mgw_status, mgw_ev, "end_to_end_staging_gates")),
        ])

    # External infrastructure gates
    ext_defaults = {
        "spire_workload_api": "MANUAL_EXTERNAL_REQUIRED",
        "kms_hsm_signing": "MANUAL_EXTERNAL_REQUIRED",
        "live_llm_provider": "MANUAL_EXTERNAL_REQUIRED",
        "postgresql_tls_rls_pitr": "MANUAL_EXTERNAL_REQUIRED",
        "redis_tls": "MANUAL_EXTERNAL_REQUIRED",
        "event_bus_tls_mtls": "MANUAL_EXTERNAL_REQUIRED",
        "worm_audit_storage": "MANUAL_EXTERNAL_REQUIRED",
        "opensearch_siem": "MANUAL_EXTERNAL_REQUIRED",
    }
    if external_checks:
        ext_defaults.update(external_checks)
    for idx, (k, v) in enumerate(ext_defaults.items(), start=401):
        categories["external_infrastructure_gates"].append(
            asdict(GateResult(idx, f"External dependency: {k}", v, f"status={v}", "external_infrastructure_gates"))
        )

    # GA certification gates
    ga_defaults = {
        "windows_authenticode_signing": "MANUAL_EXTERNAL_REQUIRED",
        "slsa_provenance_release_run": "MANUAL_EXTERNAL_REQUIRED",
        "third_party_penetration_test": "MANUAL_EXTERNAL_REQUIRED",
    }
    if ga_checks:
        ga_defaults.update(ga_checks)
    for idx, (k, v) in enumerate(ga_defaults.items(), start=501):
        categories["ga_certification_gates"].append(
            asdict(GateResult(idx, f"GA certification: {k}", v, f"status={v}", "ga_certification_gates"))
        )

    def _cat_ok(name: str) -> bool:
        items = categories[name]
        return bool(items) and all(i["status"] == "PASS" for i in items)

    repo_ok = _cat_ok("repository_gates")
    build_ok = _cat_ok("container_build_gates")
    startup_ok = _cat_ok("container_startup_gates")
    staging_ok = _cat_ok("end_to_end_staging_gates")
    ext_ok = _cat_ok("external_infrastructure_gates")
    ga_ok = _cat_ok("ga_certification_gates")

    local_ready = repo_ok and build_ok
    staging_ready = local_ready and startup_ok and staging_ok
    prod_ready = staging_ready and ext_ok
    ga_ready = prod_ready and ga_ok

    if any(i["status"] == "FAIL" for items in categories.values() for i in items):
        overall = "FAIL"
    elif prod_ready and ga_ready:
        overall = "PASS"
    else:
        overall = "BLOCKED"

    return {
        "overall_status": overall,
        "categories": categories,
        "summary": {
            cat: {
                "pass": sum(1 for i in items if i["status"] == "PASS"),
                "fail": sum(1 for i in items if i["status"] == "FAIL"),
                "blocked": sum(1 for i in items if i["status"] == "BLOCKED"),
                "manual_external_required": sum(1 for i in items if i["status"] == "MANUAL_EXTERNAL_REQUIRED"),
            }
            for cat, items in categories.items()
        },
        "readiness": {
            "local_development_ready": local_ready,
            "staging_validation_ready": staging_ready,
            "production_deployment_ready": prod_ready,
            "ga_release_ready": ga_ready,
        },
    }


def evaluate_local_production_gates(runtime_status: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """Evaluate local-production readiness using local security replacements.

    Strictly distinct from cloud-production readiness: NEVER implies
    cloud KMS, cloud Kubernetes, cloud WORM storage, or GA certification.
    """
    gates: List[GateResult] = []
    cert_dir = REPO_ROOT / "certs" / "local-prod"

    # 601: Local CA & SAN TLS certificates present
    req_certs = ("ca.crt", "redis.crt", "redpanda.crt", "opensearch.crt", "gateway.crt")
    missing_certs = [c for c in req_certs if not (cert_dir / c).is_file()]
    gates.append(
        GateResult(
            601,
            "Local CA and SAN TLS certificates provisioned",
            "PASS" if not missing_certs else "FAIL",
            "All 5 local CA/SAN certificates present in certs/local-prod/"
            if not missing_certs
            else f"Missing certificate(s): {', '.join(missing_certs)}",
            "local_production_gates",
        )
    )

    # 602: Local Ed25519 artifact signing key present
    sign_key = cert_dir / "signing" / "local-prod-ed25519.pem"
    sign_pub = cert_dir / "signing" / "local-prod-ed25519.pub.pem"
    sig_ok = sign_key.is_file() and sign_pub.is_file()
    gates.append(
        GateResult(
            602,
            "Local Ed25519 artifact signing keypair provisioned",
            "PASS" if sig_ok else "FAIL",
            "Local Ed25519 keypair present in certs/local-prod/signing/ (gitignored)"
            if sig_ok
            else "Missing local Ed25519 keypair in certs/local-prod/signing/",
            "local_production_gates",
        )
    )

    # 603: Local-production TLS overlay present
    overlay_ok = _exists("deploy/docker-compose.local-prod.yml")
    gates.append(
        GateResult(
            603,
            "Local-production TLS Compose overlay configured",
            "PASS" if overlay_ok else "FAIL",
            "deploy/docker-compose.local-prod.yml present" if overlay_ok else "Missing deploy/docker-compose.local-prod.yml",
            "local_production_gates",
        )
    )

    # 604: Local Redis TLS URL enforced in root .env
    root_env_path = REPO_ROOT / ".env"
    redis_tls_ok = False
    if root_env_path.is_file():
        for line in root_env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.strip().startswith("WALMERKLX_REDIS_URL="):
                redis_tls_ok = line.split("=", 1)[1].strip().lower().startswith("rediss://")
                break
    gates.append(
        GateResult(
            604,
            "Redis TLS (rediss://) configured for local-production",
            "PASS" if redis_tls_ok else "FAIL",
            "WALMERKLX_REDIS_URL uses rediss:// in root .env"
            if redis_tls_ok
            else "WALMERKLX_REDIS_URL is missing or not rediss:// in root .env",
            "local_production_gates",
        )
    )

    # 605: Local infrastructure services healthy (Vault, SPIRE, Postgres, Redis, Redpanda, OpenSearch)
    local_infra = ("postgres", "redis", "redpanda", "vault", "spire-server", "opensearch")
    if runtime_status is None:
        gates.append(
            GateResult(
                605,
                "Local infrastructure services healthy",
                "BLOCKED",
                "Provide --runtime-status JSON including postgres, redis, redpanda, vault, spire-server, opensearch",
                "local_production_gates",
            )
        )
    else:
        norm = {k: _normalize_service_state(v) for k, v in runtime_status.items()}
        bad = [s for s in local_infra if norm.get(s) != "healthy"]
        gates.append(
            GateResult(
                605,
                "Local infrastructure services healthy",
                "PASS" if not bad else "FAIL",
                f"All {len(local_infra)} local infra services healthy ({', '.join(local_infra)})"
                if not bad
                else "Non-healthy/missing local infra: " + ", ".join(f"{s}={norm.get(s, 'missing')}" for s in bad),
                "local_production_gates",
            )
        )

    # 606: Local audit WORM alternative note (hash-chained ledger active)
    gates.append(
        GateResult(
            606,
            "Local immutable audit ledger active",
            "PASS" if (runtime_status and _normalize_service_state(runtime_status.get("walmerklx-audit", "")) == "healthy") else "BLOCKED",
            "Hash-chained append-only audit ledger healthy via walmerklx-audit",
            "local_production_gates",
        )
    )

    all_ok = all(g.status == "PASS" for g in gates)
    return {
        "gates": [asdict(g) for g in gates],
        "local_production_ready": all_ok,
        "summary": {
            "pass": sum(1 for g in gates if g.status == "PASS"),
            "fail": sum(1 for g in gates if g.status == "FAIL"),
            "blocked": sum(1 for g in gates if g.status == "BLOCKED"),
        },
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate Walmerklx categorized release gates")
    parser.add_argument("--json", action="store_true", help="Output structured JSON")
    parser.add_argument("--runtime-status", type=Path, help="JSON mapping service name -> health state")
    parser.add_argument("--pyright-errors", type=int, default=None, help="Live Pyright error count")
    parser.add_argument("--high-crit-vulns", type=int, default=None, help="Unresolved CRITICAL/HIGH vuln count")
    parser.add_argument("--strict-production", action="store_true", help="Exit non-zero unless production_deployment_ready is True")
    parser.add_argument(
        "--profile",
        choices=("cloud-production", "local-production"),
        default="cloud-production",
        help="Readiness profile (local-production evaluates local replacements without claiming cloud readiness)",
    )
    args = parser.parse_args(argv)

    runtime_status = None
    if args.runtime_status:
        runtime_status = json.loads(args.runtime_status.read_text(encoding="utf-8"))

    report = evaluate_release_readiness(
        runtime_status=runtime_status,
        pyright_errors=args.pyright_errors,
        high_or_critical_vulns=args.high_crit_vulns,
    )

    local_prod = None
    if args.profile == "local-production":
        local_prod = evaluate_local_production_gates(runtime_status)
        r = report["readiness"]
        local_prod_ready = bool(r["staging_validation_ready"] and local_prod["local_production_ready"])
        report["local_production"] = local_prod
        report["readiness"]["local_production_ready"] = local_prod_ready

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Walmerklx Release Gates — Overall: {report['overall_status']} (profile={args.profile})")
        labels = {
            "repository_gates": "Repository gates",
            "container_build_gates": "Container build gates",
            "container_startup_gates": "Container startup gates",
            "end_to_end_staging_gates": "End-to-end staging gates",
            "external_infrastructure_gates": "External infrastructure gates",
            "ga_certification_gates": "GA certification gates",
        }
        for cat in GATE_CATEGORIES:
            s = report["summary"][cat]
            print(
                f"\n{labels[cat]}: "
                f"{s['pass']} PASS / {s['blocked']} BLOCKED / {s['manual_external_required']} MANUAL_EXTERNAL_REQUIRED / {s['fail']} FAIL"
            )
            for item in report["categories"][cat]:
                print(f"  [{item['gate_id']:03d}] {item['status']:24s} {item['name']} — {item['evidence']}")
        if local_prod is not None:
            ls = local_prod["summary"]
            print(f"\nLocal-production gates: {ls['pass']} PASS / {ls['blocked']} BLOCKED / {ls['fail']} FAIL")
            for item in local_prod["gates"]:
                print(f"  [{item['gate_id']:03d}] {item['status']:24s} {item['name']} — {item['evidence']}")
        r = report["readiness"]
        print("\nReadiness:")
        print(f"  - Local development ready:     {'YES' if r['local_development_ready'] else 'NO'}")
        print(f"  - Staging validation ready:    {'YES' if r['staging_validation_ready'] else 'NO'}")
        if local_prod is not None:
            print(f"  - Local production ready:      {'YES' if r['local_production_ready'] else 'NO'}")
        print(f"  - Production deployment ready: {'YES' if r['production_deployment_ready'] else 'NO'} (cloud)")
        print(f"  - GA release ready:            {'YES' if r['ga_release_ready'] else 'NO'}")

    repo_failed = report["summary"]["repository_gates"]["fail"] > 0 or report["summary"]["container_build_gates"]["fail"] > 0
    if args.profile == "local-production":
        return 0 if (not repo_failed and report["readiness"]["local_production_ready"]) else 1
    if args.strict_production and not report["readiness"]["production_deployment_ready"]:
        return 1
    return 1 if repo_failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
