"""walmerklx-model-gateway (:8105) — First-Class Hardened LLM Gateway Service."""

from __future__ import annotations

import logging
import os
import sys
import time
from typing import Any, Dict, List, Optional

from fastapi import Depends, HTTPException
from pydantic import BaseModel

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.normpath(os.path.join(_HERE, ".."))
for _p in (_REPO_ROOT, _HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from gateway_engine import (
    CompletionGatewayRequest,
    ModelGatewayEngine,
    ModelGatewayError,
    ModelSpec,
    is_mock_allowed_env,
)
from walmerklx_platform.common.auth import (
    AuthPrincipal,
    enforce_tenant_boundary,
    require_principal,
    require_scope,
)
from walmerklx_platform.common.observability import (
    EventCategory,
    log_event,
    record_dlp_detection,
    record_model_invocation,
    record_prompt_injection,
    trace_span,
)
from walmerklx_platform.common.service_runtime import create_service_app

_LOGGER = logging.getLogger("walmerklx-model-gateway")
from walmerklx_platform.common.walmerklx_env import (
    has_live_llm_key,
    is_mock_llm_enabled,
    is_production,
)

ENGINE = ModelGatewayEngine()

app = create_service_app(
    service_name="walmerklx-model-gateway",
    description="First-class LLM gateway with allowlists, quotas, budgets, replay guard, redaction, fallback & eval promotion",
    require_llm=True,
    readiness_check=lambda: {
        "allowlist_loaded": len(ENGINE.allowlist) > 0,
        "dlp_scanner_ready": len(ENGINE.dlp.rules) > 0,
        "prompt_guard_ready": len(ENGINE.guardrail.vectors) > 0,
        "mock_llm_policy_ok": is_mock_allowed_env() or (not is_mock_llm_enabled()),
        "live_provider_ready": (not is_production()) or has_live_llm_key(),
    },
)


class ChatCompletionPayload(BaseModel):
    tenant_id: str
    agent_id: str
    model: str = "gemini-3.5-flash-lite"
    messages: List[Dict[str, str]]
    prompt_version: str = "v1.0.0"
    data_classification: str = "INTERNAL"
    temperature: float = 0.2
    max_tokens: int = 512
    top_p: Optional[float] = None
    response_format: str = "text"
    request_nonce: Optional[str] = None
    request_timestamp: Optional[float] = None
    data_residency: Optional[str] = None
    fallback_models: List[str] = []


class DlpRequest(BaseModel):
    tenant_id: str
    text: str


class EvaluatePromotionPayload(BaseModel):
    provider: str
    model: str
    model_version: str
    input_cost_per_1k: float = 0.0002
    output_cost_per_1k: float = 0.0006
    max_data_classification: str = "INTERNAL"
    training_opt_out: bool = True
    zero_data_retention: bool = True
    allowed_regions: List[str] = ["GLOBAL", "US", "EU"]
    accuracy_score: float
    safety_pass_rate: float
    p95_latency_ms: float
    injection_block_rate: Optional[float] = None
    hallucination_rate: Optional[float] = None
    evaluator: str = "automated-eval"


class RevokeModelPayload(BaseModel):
    reason: str = "Revoked by administrator"


class RegisterPromptPayload(BaseModel):
    prompt_id: str
    version: str
    template: str
    status: str = "active"
    description: str = ""


class SetQuotaPayload(BaseModel):
    max_requests: int
    max_tokens: int


class SetBudgetPayload(BaseModel):
    max_budget_usd: float


class FallbackPolicyPayload(BaseModel):
    primary_model: str
    fallback_models: List[str]


@app.get("/v1/models")
def list_models(principal: AuthPrincipal = Depends(require_principal)):
    return {
        "tenant_id": principal.tenant_id,
        "models": {
            name: {
                "provider": s.provider,
                "model_version": s.model_version,
                "max_data_classification": s.max_data_classification,
                "training_opt_out": s.training_opt_out,
                "zero_data_retention": s.zero_data_retention,
                "allowed_regions": list(s.allowed_regions),
                "max_output_tokens": s.max_output_tokens,
                "allowed_tenants": list(s.allowed_tenants) if s.allowed_tenants is not None else None,
                "promoted": s.promoted,
                "revoked": s.revoked,
                "deprecation_reason": s.deprecation_reason,
            }
            for name, s in ENGINE.allowlist.items()
        },
    }


@app.get("/v1/models/history")
def get_model_history(principal: AuthPrincipal = Depends(require_scope("admin:models"))):
    history = ENGINE.get_model_version_history()
    return {"count": len(history), "history": history}


@app.get("/v1/models/evaluations")
def get_model_evaluations(principal: AuthPrincipal = Depends(require_scope("admin:models"))):
    evaluations = ENGINE.get_evaluation_history()
    return {"count": len(evaluations), "evaluations": evaluations}


@app.post("/v1/models/evaluate")
def evaluate_model_promotion(
    payload: EvaluatePromotionPayload,
    principal: AuthPrincipal = Depends(require_scope("admin:models")),
):
    spec = ModelSpec(
        provider=payload.provider,
        model=payload.model,
        model_version=payload.model_version,
        input_cost_per_1k=payload.input_cost_per_1k,
        output_cost_per_1k=payload.output_cost_per_1k,
        max_data_classification=payload.max_data_classification,
        training_opt_out=payload.training_opt_out,
        zero_data_retention=payload.zero_data_retention,
        allowed_regions=tuple(payload.allowed_regions),
        promoted=False,
    )
    try:
        return ENGINE.evaluate_and_promote(
            spec,
            accuracy_score=payload.accuracy_score,
            safety_pass_rate=payload.safety_pass_rate,
            p95_latency_ms=payload.p95_latency_ms,
            injection_block_rate=payload.injection_block_rate,
            hallucination_rate=payload.hallucination_rate,
            evaluator=payload.evaluator,
        )
    except ModelGatewayError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@app.post("/v1/models/{model_name:path}/revoke")
def revoke_model(
    model_name: str,
    payload: RevokeModelPayload,
    principal: AuthPrincipal = Depends(require_scope("admin:models")),
):
    try:
        return ENGINE.revoke_model(model_name, reason=payload.reason)
    except ModelGatewayError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@app.get("/v1/providers/health")
def get_providers_health(principal: AuthPrincipal = Depends(require_principal)):
    return {"providers": ENGINE.get_provider_health()}


@app.get("/v1/prompts")
def list_prompts(principal: AuthPrincipal = Depends(require_principal)):
    prompts = ENGINE.list_prompt_versions()
    return {"count": len(prompts), "prompts": prompts}


@app.post("/v1/prompts")
def register_prompt(
    payload: RegisterPromptPayload,
    principal: AuthPrincipal = Depends(require_scope("admin:models")),
):
    try:
        spec = ENGINE.register_prompt_version(
            prompt_id=payload.prompt_id,
            version=payload.version,
            template=payload.template,
            status=payload.status,
            description=payload.description,
        )
        return {
            "prompt_id": spec.prompt_id,
            "version": spec.version,
            "template_hash": spec.template_hash,
            "status": spec.status,
            "created_at": spec.created_at,
        }
    except ModelGatewayError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@app.get("/v1/quotas/{tenant_id}")
def get_tenant_quota(tenant_id: str, principal: AuthPrincipal = Depends(require_principal)):
    enforce_tenant_boundary(principal, tenant_id)
    return ENGINE.get_tenant_usage(tenant_id)


@app.put("/v1/quotas/{tenant_id}")
def set_tenant_quota(
    tenant_id: str,
    payload: SetQuotaPayload,
    principal: AuthPrincipal = Depends(require_scope("admin:models")),
):
    try:
        ENGINE.set_tenant_quota(
            tenant_id,
            max_requests=payload.max_requests,
            max_tokens=payload.max_tokens,
        )
        return ENGINE.get_tenant_usage(tenant_id)
    except ModelGatewayError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@app.get("/v1/budgets/{tenant_id}/{agent_id}")
def get_agent_budget(
    tenant_id: str,
    agent_id: str,
    principal: AuthPrincipal = Depends(require_principal),
):
    enforce_tenant_boundary(principal, tenant_id)
    return ENGINE.get_agent_usage(tenant_id, agent_id)


@app.put("/v1/budgets/{tenant_id}/{agent_id}")
def set_agent_budget(
    tenant_id: str,
    agent_id: str,
    payload: SetBudgetPayload,
    principal: AuthPrincipal = Depends(require_scope("admin:models")),
):
    try:
        ENGINE.set_agent_budget(tenant_id, agent_id, payload.max_budget_usd)
        return ENGINE.get_agent_usage(tenant_id, agent_id)
    except ModelGatewayError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@app.put("/v1/fallback-policy")
def set_fallback_policy(
    payload: FallbackPolicyPayload,
    principal: AuthPrincipal = Depends(require_scope("admin:models")),
):
    ENGINE.set_fallback_policy(payload.primary_model, tuple(payload.fallback_models))
    return {
        "primary_model": payload.primary_model,
        "fallback_models": payload.fallback_models,
    }


@app.post("/v1/dlp/scan")
def scan_dlp(req: DlpRequest, principal: AuthPrincipal = Depends(require_principal)):
    enforce_tenant_boundary(principal, req.tenant_id)
    findings = ENGINE.dlp.scan(req.text)
    if findings:
        record_dlp_detection(tenant_id=req.tenant_id, rule_type="scan", action="detected", count=len(findings))
        log_event(
            _LOGGER,
            level=logging.WARNING,
            category=EventCategory.DLP_DETECTION,
            event_name="dlp.scan.detected",
            message=f"DLP scan detected {len(findings)} finding(s)",
            tenant_id=req.tenant_id,
            attributes={"findings_count": len(findings)},
        )
    return {"tenant_id": req.tenant_id, "findings_count": len(findings), "findings": findings}


@app.post("/v1/dlp/redact")
def redact_dlp(req: DlpRequest, principal: AuthPrincipal = Depends(require_principal)):
    enforce_tenant_boundary(principal, req.tenant_id)
    redacted, findings = ENGINE.dlp.redact(req.text)
    if findings:
        record_dlp_detection(tenant_id=req.tenant_id, rule_type="redact", action="redacted", count=len(findings))
        log_event(
            _LOGGER,
            level=logging.WARNING,
            category=EventCategory.DLP_DETECTION,
            event_name="dlp.redact.applied",
            message=f"DLP redaction applied ({len(findings)} finding(s))",
            tenant_id=req.tenant_id,
            attributes={"findings_count": len(findings)},
        )
    return {"tenant_id": req.tenant_id, "redacted_text": redacted, "findings_count": len(findings)}


@app.post("/v1/chat/completions")
def create_chat_completion(
    req: ChatCompletionPayload,
    principal: AuthPrincipal = Depends(require_scope("models:invoke")),
):
    enforce_tenant_boundary(principal, req.tenant_id)
    start = time.perf_counter()
    with trace_span(
        "walmerklx.model.request",
        attributes={
            "walmerklx.tenant_id": req.tenant_id,
            "walmerklx.agent_id": req.agent_id,
            "gen_ai.request.model": req.model,
            "walmerklx.prompt_version": req.prompt_version,
        },
    ) as span:
        try:
            resp = ENGINE.complete(
                CompletionGatewayRequest(
                    tenant_id=req.tenant_id,
                    agent_id=req.agent_id,
                    model=req.model,
                    messages=req.messages,
                    prompt_version=req.prompt_version,
                    data_classification=req.data_classification,
                    temperature=req.temperature,
                    max_tokens=req.max_tokens,
                    top_p=req.top_p,
                    response_format=req.response_format,
                    request_nonce=req.request_nonce,
                    request_timestamp=req.request_timestamp,
                    data_residency=req.data_residency,
                    fallback_models=tuple(req.fallback_models),
                )
            )
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            usage = resp.get("usage", {}) if isinstance(resp, dict) else {}
            in_tok = int(usage.get("input_tokens", usage.get("prompt_tokens", 0)) or 0)
            out_tok = int(usage.get("output_tokens", usage.get("completion_tokens", 0)) or 0)
            cost_usd = float(resp.get("cost_usd", 0.0) if isinstance(resp, dict) else 0.0)
            provider = str(resp.get("provider", "unknown") if isinstance(resp, dict) else "unknown")
            span.set_attribute("gen_ai.usage.input_tokens", in_tok)
            span.set_attribute("gen_ai.usage.output_tokens", out_tok)
            record_model_invocation(
                tenant_id=req.tenant_id,
                agent_id=req.agent_id,
                provider=provider,
                model=req.model,
                latency_ms=elapsed_ms,
                input_tokens=in_tok,
                output_tokens=out_tok,
                cost_usd=cost_usd,
            )
            log_event(
                _LOGGER,
                category=EventCategory.MODEL_INVOCATION,
                event_name="model.completion.ok",
                message=f"Model completion completed for model={req.model}",
                tenant_id=req.tenant_id,
                agent_id=req.agent_id,
                attributes={
                    "model": req.model,
                    "provider": provider,
                    "prompt_version": req.prompt_version,
                    "latency_ms": round(elapsed_ms, 3),
                    "input_tokens": in_tok,
                    "output_tokens": out_tok,
                    "cost_usd": cost_usd,
                },
            )
            return resp
        except ModelGatewayError as exc:
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            err_msg = str(exc).lower()
            if "injection" in err_msg:
                record_prompt_injection(tenant_id=req.tenant_id, agent_id=req.agent_id, action="blocked")
                log_event(
                    _LOGGER,
                    level=logging.WARNING,
                    category=EventCategory.PROMPT_INJECTION,
                    event_name="model.prompt_injection.blocked",
                    message="Prompt injection blocked by model gateway",
                    tenant_id=req.tenant_id,
                    agent_id=req.agent_id,
                    attributes={"model": req.model, "status_code": exc.status_code, "latency_ms": round(elapsed_ms, 3)},
                )
            elif "dlp" in err_msg:
                record_dlp_detection(tenant_id=req.tenant_id, rule_type="gateway", action="blocked")
            raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@app.get("/v1/audit/{tenant_id}/verify")
def verify_model_audit(tenant_id: str, principal: AuthPrincipal = Depends(require_principal)):
    enforce_tenant_boundary(principal, tenant_id)
    return ENGINE.verify_audit_chain(tenant_id)


@app.get("/v1/audit/{tenant_id}")
def get_model_audit(tenant_id: str, principal: AuthPrincipal = Depends(require_principal)):
    enforce_tenant_boundary(principal, tenant_id)
    records = ENGINE.get_audit_records(tenant_id)
    return {"tenant_id": tenant_id, "count": len(records), "records": records}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8105")))
