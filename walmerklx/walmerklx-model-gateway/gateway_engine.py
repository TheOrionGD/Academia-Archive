"""First-class Hardened Model Gateway Engine for Walmerklx.

Provides:
- Provider abstraction with live HTTP adapters (Google Gemini, Groq, OpenAI-compatible).
- Model allowlists with lifecycle, version tracking, drift detection & eval-gated promotion.
- Strict request & response schema validation (including JSON format verification).
- Real DLP prompt AND response redaction (overlap-safe, audit-safe without raw secrets).
- Prompt-injection & data-exfiltration detection (inbound and outbound).
- Provider-specific data handling rules (classification, training opt-out, ZDR, residency).
- Tenant-level quotas & per-agent USD budgets with pre-call reservation checks.
- Prompt versioning registry & format validation.
- Provider outage handling (3-state CLOSED / OPEN / HALF_OPEN circuit breaker).
- Request replay protection (TTL-bounded nonce store + optional timestamp freshness).
- Server-enforced model fallback policy across approved live providers ONLY.
- Explicit dev/test-only mock guard (never falls back to mocks in production or staging).
- Hash-chained immutable 11-field audit records for every ALLOW and DENY decision.
"""

from __future__ import annotations

import abc
import copy
import hashlib
import json
import math
import os
import re
import threading
import time
import uuid
from dataclasses import dataclass
from typing import Any, Dict, FrozenSet, List, Optional, Tuple

import httpx

from security.dlp import DLPScanner, sanitize_findings_for_audit
from security.guardrails import PromptGuardrail
from walmerklx_platform.common.walmerklx_env import (
    get_env_name,
    is_mock_llm_enabled,
    is_production,
)

VALID_ROLES: FrozenSet[str] = frozenset({"system", "user", "assistant", "tool"})
VALID_RESPONSE_FORMATS: FrozenSet[str] = frozenset({"text", "json"})
CLASSIFICATION_RANK: Dict[str, int] = {
    "PUBLIC": 1,
    "INTERNAL": 2,
    "CONFIDENTIAL": 3,
    "RESTRICTED": 4,
}
_PROMPT_VERSION_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._\-+]{0,63}$")
_MAX_MESSAGES = 200
_MAX_MESSAGE_CHARS = 100_000
_MAX_TOTAL_INPUT_CHARS = 400_000
_GENESIS_HASH = "0" * 64


def is_mock_allowed_env() -> bool:
    """Mocks are permitted ONLY in explicitly marked development or test environments."""
    raw_env = os.getenv("WALMERKLX_ENV", "").strip().lower()
    if raw_env in ("prod", "production", "stage", "staging"):
        return False
    if raw_env in ("dev", "development", "test"):
        return True
    # Fall back to canonical helper if WALMERKLX_ENV is unset
    return get_env_name() == "development"


def _is_strict_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def _is_strict_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def _estimate_tokens(text: str) -> int:
    if not text:
        return 0
    return max(1, (len(text) + 3) // 4)


def _canonical_json(data: Dict[str, Any]) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), default=str)


def _sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class ModelGatewayError(RuntimeError):
    def __init__(
        self,
        message: str,
        status_code: int = 403,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.status_code = status_code
        self.details = details or {}


class ProviderClientError(RuntimeError):
    """Non-transient 4xx error from an upstream provider (does not trip circuit breaker)."""


@dataclass(frozen=True)
class ModelSpec:
    provider: str
    model: str
    model_version: str
    input_cost_per_1k: float
    output_cost_per_1k: float
    max_data_classification: str = "CONFIDENTIAL"
    training_opt_out: bool = True
    promoted: bool = True
    revoked: bool = False
    deprecation_reason: Optional[str] = None
    max_context_tokens: int = 128_000
    max_output_tokens: int = 8192
    allowed_tenants: Optional[Tuple[str, ...]] = None
    allowed_regions: Tuple[str, ...] = ("GLOBAL", "US", "EU")
    zero_data_retention: bool = True
    allow_pii: bool = False
    redaction_required: bool = True


@dataclass(frozen=True)
class ProviderResult:
    text: str
    prompt_tokens: int
    completion_tokens: int
    reported_model_version: Optional[str] = None
    finish_reason: Optional[str] = None


@dataclass(frozen=True)
class PromptVersionSpec:
    prompt_id: str
    version: str
    template_hash: str
    status: str = "active"  # active | deprecated | revoked
    created_at: float = 0.0
    description: str = ""


@dataclass(frozen=True)
class TenantQuota:
    max_requests: int
    max_tokens: int


class LLMProvider(abc.ABC):
    @property
    @abc.abstractmethod
    def name(self) -> str: ...

    @abc.abstractmethod
    def generate(
        self,
        *,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int,
    ) -> ProviderResult: ...


class DevOnlyMockProvider(LLMProvider):
    """Explicit development/test-only provider. Strictly blocked in staging and production."""

    @property
    def name(self) -> str:
        return "dev-mock"

    def generate(
        self,
        *,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int,
    ) -> ProviderResult:
        if not is_mock_allowed_env():
            raise ModelGatewayError(
                "Mock LLM provider is strictly forbidden outside development/test environments.",
                status_code=503,
            )
        prompt_text = " ".join(m.get("content", "") for m in messages)
        return ProviderResult(
            text=f"[dev-mock:{model}] processed {len(messages)} message(s).",
            prompt_tokens=_estimate_tokens(prompt_text),
            completion_tokens=12,
            reported_model_version="dev-mock-v1",
            finish_reason="stop",
        )


class GoogleGeminiProvider(LLMProvider):
    """Live Google Gemini HTTP adapter."""

    def __init__(self, api_key: str, *, timeout_seconds: float = 30.0, base_url: str = "https://generativelanguage.googleapis.com"):
        self._api_key = api_key
        self._timeout = timeout_seconds
        self._base_url = base_url.rstrip("/")

    @property
    def name(self) -> str:
        return "google-gemini"

    def generate(
        self,
        *,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int,
    ) -> ProviderResult:
        system_parts = [m["content"] for m in messages if m["role"] == "system"]
        contents = [
            {
                "role": "model" if m["role"] == "assistant" else "user",
                "parts": [{"text": m["content"]}],
            }
            for m in messages
            if m["role"] != "system"
        ]
        if not contents:
            contents = [{"role": "user", "parts": [{"text": ""}]}]

        payload: Dict[str, Any] = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
            },
        }
        if system_parts:
            payload["systemInstruction"] = {"parts": [{"text": "\n".join(system_parts)}]}

        url = f"{self._base_url}/v1beta/models/{model}:generateContent"
        resp = httpx.post(
            url,
            params={"key": self._api_key},
            json=payload,
            timeout=self._timeout,
        )
        if 400 <= resp.status_code < 500 and resp.status_code != 429:
            raise ProviderClientError(f"Gemini client error ({resp.status_code}): {resp.text[:200]}")
        resp.raise_for_status()
        data = resp.json()
        candidates = data.get("candidates") or []
        if not candidates:
            raise RuntimeError("Gemini returned no candidates.")
        parts = candidates[0].get("content", {}).get("parts") or []
        text = "".join(str(p.get("text", "")) for p in parts)
        usage = data.get("usageMetadata") or {}
        prompt_tokens = int(usage.get("promptTokenCount", _estimate_tokens(" ".join(m["content"] for m in messages))))
        completion_tokens = int(usage.get("candidatesTokenCount", _estimate_tokens(text)))
        return ProviderResult(
            text=text,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            reported_model_version=data.get("modelVersion"),
            finish_reason=candidates[0].get("finishReason"),
        )


class OpenAICompatibleProvider(LLMProvider):
    """Live OpenAI-compatible chat completions adapter (used for Groq, OpenAI, vLLM, etc.)."""

    def __init__(
        self,
        *,
        provider_name: str,
        api_key: str,
        base_url: str,
        timeout_seconds: float = 30.0,
    ):
        self._provider_name = provider_name
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout_seconds

    @property
    def name(self) -> str:
        return self._provider_name

    def generate(
        self,
        *,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int,
    ) -> ProviderResult:
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        resp = httpx.post(
            f"{self._base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=self._timeout,
        )
        if 400 <= resp.status_code < 500 and resp.status_code != 429:
            raise ProviderClientError(f"{self._provider_name} client error ({resp.status_code}): {resp.text[:200]}")
        resp.raise_for_status()
        data = resp.json()
        choices = data.get("choices") or []
        if not choices:
            raise RuntimeError(f"{self._provider_name} returned no choices.")
        message = choices[0].get("message") or {}
        text = str(message.get("content", ""))
        usage = data.get("usage") or {}
        prompt_tokens = int(usage.get("prompt_tokens", _estimate_tokens(" ".join(m["content"] for m in messages))))
        completion_tokens = int(usage.get("completion_tokens", _estimate_tokens(text)))
        return ProviderResult(
            text=text,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            reported_model_version=data.get("model"),
            finish_reason=choices[0].get("finish_reason"),
        )


def _is_valid_api_key(key: str) -> bool:
    clean = (key or "").strip()
    return bool(clean) and not clean.startswith("your_") and clean.lower() not in ("mock", "test", "placeholder")


def build_default_providers() -> Dict[str, LLMProvider]:
    """Build live provider adapters from environment variables. Never silently injects mocks."""
    providers: Dict[str, LLMProvider] = {}
    gemini_key = (
        os.getenv("GEMINI_API_KEY")
        or os.getenv("GOOGLE_API_KEY")
        or os.getenv("GOOGLE_GENAI_API_KEY")
        or ""
    ).strip()
    if _is_valid_api_key(gemini_key):
        providers["google-gemini"] = GoogleGeminiProvider(api_key=gemini_key)

    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    if _is_valid_api_key(groq_key):
        providers["groq"] = OpenAICompatibleProvider(
            provider_name="groq",
            api_key=groq_key,
            base_url=os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1"),
        )

    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    if _is_valid_api_key(openai_key):
        providers["openai"] = OpenAICompatibleProvider(
            provider_name="openai",
            api_key=openai_key,
            base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        )

    return providers


@dataclass
class ProviderCircuitState:
    failures: int = 0
    open_until: float = 0.0
    half_open: bool = False
    failure_threshold: int = 3
    cooldown_seconds: float = 30.0
    last_error: Optional[str] = None
    last_success_at: Optional[float] = None
    last_failure_at: Optional[float] = None

    def state(self, now: float) -> str:
        if self.open_until > 0.0:
            if now < self.open_until:
                return "OPEN"
            return "HALF_OPEN"
        return "CLOSED"

    def allow_request(self, now: float) -> bool:
        st = self.state(now)
        if st == "CLOSED":
            return True
        if st == "HALF_OPEN":
            if not self.half_open:
                self.half_open = True
                return True
            return False
        return False

    def is_open(self, now: float) -> bool:
        return self.state(now) == "OPEN"

    def record_success(self, now: Optional[float] = None) -> None:
        self.failures = 0
        self.open_until = 0.0
        self.half_open = False
        self.last_error = None
        self.last_success_at = now if now is not None else time.time()

    def record_failure(self, now: float, error: Optional[str] = None) -> None:
        self.failures += 1
        self.last_failure_at = now
        self.last_error = error
        if self.half_open or self.failures >= self.failure_threshold:
            self.half_open = False
            self.open_until = now + self.cooldown_seconds


def default_model_allowlist() -> Dict[str, ModelSpec]:
    return {
        "gemini-3.5-flash-lite": ModelSpec(
            provider="google-gemini",
            model="gemini-3.5-flash-lite",
            model_version="2026-10-01",
            input_cost_per_1k=0.0001,
            output_cost_per_1k=0.0004,
            max_data_classification="CONFIDENTIAL",
            training_opt_out=True,
            promoted=True,
            allowed_regions=("GLOBAL", "US", "EU"),
            zero_data_retention=True,
            allow_pii=False,
            redaction_required=True,
        ),
        "openai/gpt-oss-20b": ModelSpec(
            provider="groq",
            model="openai/gpt-oss-20b",
            model_version="2026-09-15",
            input_cost_per_1k=0.0002,
            output_cost_per_1k=0.0006,
            max_data_classification="INTERNAL",
            training_opt_out=True,
            promoted=True,
            allowed_regions=("US",),
            zero_data_retention=False,
            allow_pii=False,
            redaction_required=True,
        ),
    }


@dataclass
class CompletionGatewayRequest:
    tenant_id: str
    agent_id: str
    model: str
    messages: List[Dict[str, str]]
    prompt_version: str = "v1.0.0"
    data_classification: str = "INTERNAL"
    temperature: float = 0.2
    max_tokens: int = 512
    request_nonce: Optional[str] = None
    request_timestamp: Optional[float] = None
    fallback_models: Tuple[str, ...] = ()
    data_residency: Optional[str] = None
    top_p: Optional[float] = None
    response_format: str = "text"


class ModelGatewayEngine:
    """First-class production LLM gateway with quotas, budgets, replay guard, circuit breaker & audit."""

    def __init__(
        self,
        *,
        providers: Optional[Dict[str, LLMProvider]] = None,
        allowlist: Optional[Dict[str, ModelSpec]] = None,
        tenant_max_requests: int = 1000,
        tenant_max_tokens: int = 500_000,
        agent_max_budget_usd: float = 25.0,
        nonce_ttl_seconds: float = 300.0,
        max_seen_nonces: int = 50_000,
        max_clock_skew_seconds: float = 300.0,
        max_fallback_depth: int = 4,
        enforce_registered_prompts: bool = False,
        fallback_policies: Optional[Dict[str, Tuple[str, ...]]] = None,
    ):
        self.dlp = DLPScanner()
        self.guardrail = PromptGuardrail()
        self.providers: Dict[str, LLMProvider] = (
            providers if providers is not None else build_default_providers()
        )
        self.allowlist: Dict[str, ModelSpec] = (
            dict(allowlist) if allowlist is not None else default_model_allowlist()
        )
        self.tenant_max_requests = tenant_max_requests
        self.tenant_max_tokens = tenant_max_tokens
        self.agent_max_budget_usd = agent_max_budget_usd
        self.nonce_ttl_seconds = nonce_ttl_seconds
        self.max_seen_nonces = max_seen_nonces
        self.max_clock_skew_seconds = max_clock_skew_seconds
        self.max_fallback_depth = max_fallback_depth
        self.enforce_registered_prompts = enforce_registered_prompts

        self._lock = threading.RLock()
        self._circuits: Dict[str, ProviderCircuitState] = {}
        self._seen_nonces: Dict[Tuple[str, str], float] = {}
        self._tenant_quotas: Dict[str, TenantQuota] = {}
        self._tenant_requests: Dict[str, int] = {}
        self._tenant_tokens: Dict[str, int] = {}
        self._agent_budgets: Dict[Tuple[str, str], float] = {}
        self._agent_spend: Dict[Tuple[str, str], float] = {}
        self._fallback_policies: Dict[str, Tuple[str, ...]] = (
            dict(fallback_policies) if fallback_policies is not None else {}
        )
        self._prompt_registry: Dict[str, PromptVersionSpec] = {}
        self._model_version_history: List[Dict[str, Any]] = []
        self._evaluation_history: List[Dict[str, Any]] = []
        self._audit_records: Dict[str, List[Dict[str, Any]]] = {}

    def _get_circuit(self, provider_name: str) -> ProviderCircuitState:
        return self._circuits.setdefault(provider_name, ProviderCircuitState())

    # ── Audit Chain Helpers ──────────────────────────────────────────────────

    def _append_audit_record(self, tenant_id: str, record: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            tenant_log = self._audit_records.setdefault(tenant_id, [])
            prev_hash = tenant_log[-1]["record_hash"] if tenant_log else _GENESIS_HASH
            stored = copy.deepcopy(record)
            stored["prev_hash"] = prev_hash
            payload_for_hash = {k: v for k, v in stored.items() if k != "record_hash"}
            stored["record_hash"] = _sha256_hex(_canonical_json(payload_for_hash))
            tenant_log.append(stored)
            return copy.deepcopy(stored)

    def _record_deny(
        self,
        *,
        req: CompletionGatewayRequest,
        started: float,
        reason: str,
        provider: str = "gateway",
        model_version: str = "unknown",
        safety_result: Optional[Dict[str, Any]] = None,
        redaction_result: Optional[Dict[str, Any]] = None,
        attempted_models: Optional[List[Dict[str, str]]] = None,
    ) -> None:
        latency_ms = round((time.time() - started) * 1000.0, 2)
        safe_tenant = req.tenant_id.strip() if isinstance(req.tenant_id, str) and req.tenant_id.strip() else "_invalid_"
        deny_record: Dict[str, Any] = {
            "response_id": f"cmp_{uuid.uuid4().hex}",
            "tenant_id": safe_tenant,
            "agent_id": req.agent_id if isinstance(req.agent_id, str) else "",
            "provider": provider,
            "model": req.model if isinstance(req.model, str) else "",
            "model_version": model_version,
            "prompt_version": req.prompt_version if isinstance(req.prompt_version, str) else "",
            "generation_settings": {
                "temperature": req.temperature if _is_strict_number(req.temperature) else None,
                "max_tokens": req.max_tokens if _is_strict_int(req.max_tokens) else None,
                "top_p": req.top_p if _is_strict_number(req.top_p) else None,
                "response_format": req.response_format,
            },
            "token_counts": {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0,
            },
            "latency_ms": latency_ms,
            "cost_estimate_usd": 0.0,
            "safety_result": safety_result or {
                "inbound_safe": False,
                "inbound_score": 0.0,
                "outbound_safe": True,
                "outbound_score": 0.0,
                "blocked_reason": reason,
            },
            "redaction_result": redaction_result or {
                "inbound_redactions": 0,
                "outbound_redactions": 0,
                "inbound_rules": [],
                "outbound_rules": [],
                "redacted": False,
            },
            "final_policy_decision": "DENY",
            "deny_reason": reason,
            "fallback_used": False,
            "attempted_models": attempted_models or [],
        }
        self._append_audit_record(safe_tenant, deny_record)

    def get_audit_records(self, tenant_id: str) -> List[Dict[str, Any]]:
        with self._lock:
            return copy.deepcopy(self._audit_records.get(tenant_id, []))

    def verify_audit_chain(self, tenant_id: str) -> Dict[str, Any]:
        with self._lock:
            records = self._audit_records.get(tenant_id, [])
            expected_prev = _GENESIS_HASH
            for idx, rec in enumerate(records):
                if rec.get("prev_hash") != expected_prev:
                    return {
                        "valid": False,
                        "tenant_id": tenant_id,
                        "checked": idx + 1,
                        "error": f"prev_hash mismatch at index {idx}",
                    }
                payload_for_hash = {k: v for k, v in rec.items() if k != "record_hash"}
                recomputed = _sha256_hex(_canonical_json(payload_for_hash))
                if rec.get("record_hash") != recomputed:
                    return {
                        "valid": False,
                        "tenant_id": tenant_id,
                        "checked": idx + 1,
                        "error": f"record_hash mismatch at index {idx}",
                    }
                expected_prev = rec["record_hash"]
            return {
                "valid": True,
                "tenant_id": tenant_id,
                "checked": len(records),
                "head_hash": expected_prev,
            }

    # ── Prompt Versioning Registry ───────────────────────────────────────────

    def register_prompt_version(
        self,
        *,
        prompt_id: str,
        version: str,
        template: str,
        status: str = "active",
        description: str = "",
    ) -> PromptVersionSpec:
        if not prompt_id or not isinstance(prompt_id, str):
            raise ModelGatewayError("prompt_id must be a non-empty string.", status_code=422)
        if not _PROMPT_VERSION_RE.match(version or ""):
            raise ModelGatewayError(f"Invalid prompt version format '{version}'.", status_code=422)
        if status not in ("active", "deprecated", "revoked"):
            raise ModelGatewayError(f"Invalid prompt status '{status}'.", status_code=422)
        spec = PromptVersionSpec(
            prompt_id=prompt_id,
            version=version,
            template_hash=_sha256_hex(template),
            status=status,
            created_at=time.time(),
            description=description,
        )
        with self._lock:
            self._prompt_registry[version] = spec
        return spec

    def list_prompt_versions(self) -> List[Dict[str, Any]]:
        with self._lock:
            return [
                {
                    "prompt_id": s.prompt_id,
                    "version": s.version,
                    "template_hash": s.template_hash,
                    "status": s.status,
                    "created_at": s.created_at,
                    "description": s.description,
                }
                for s in self._prompt_registry.values()
            ]

    # ── Quotas, Budgets, Fallback & Provider Health ──────────────────────────

    def set_tenant_quota(self, tenant_id: str, *, max_requests: int, max_tokens: int) -> None:
        if not _is_strict_int(max_requests) or max_requests < 0:
            raise ModelGatewayError("max_requests must be a non-negative integer.", status_code=422)
        if not _is_strict_int(max_tokens) or max_tokens < 0:
            raise ModelGatewayError("max_tokens must be a non-negative integer.", status_code=422)
        with self._lock:
            self._tenant_quotas[tenant_id] = TenantQuota(max_requests=max_requests, max_tokens=max_tokens)

    def get_tenant_usage(self, tenant_id: str) -> Dict[str, Any]:
        with self._lock:
            quota = self._tenant_quotas.get(
                tenant_id,
                TenantQuota(max_requests=self.tenant_max_requests, max_tokens=self.tenant_max_tokens),
            )
            return {
                "tenant_id": tenant_id,
                "requests_used": self._tenant_requests.get(tenant_id, 0),
                "max_requests": quota.max_requests,
                "tokens_used": self._tenant_tokens.get(tenant_id, 0),
                "max_tokens": quota.max_tokens,
            }

    def set_agent_budget(self, tenant_id: str, agent_id: str, max_budget_usd: float) -> None:
        if not _is_strict_number(max_budget_usd) or max_budget_usd < 0.0:
            raise ModelGatewayError("max_budget_usd must be a non-negative finite number.", status_code=422)
        with self._lock:
            self._agent_budgets[(tenant_id, agent_id)] = float(max_budget_usd)

    def get_agent_usage(self, tenant_id: str, agent_id: str) -> Dict[str, Any]:
        with self._lock:
            limit = self._agent_budgets.get((tenant_id, agent_id), self.agent_max_budget_usd)
            spend = self._agent_spend.get((tenant_id, agent_id), 0.0)
            return {
                "tenant_id": tenant_id,
                "agent_id": agent_id,
                "spend_usd": round(spend, 6),
                "max_budget_usd": limit,
                "remaining_usd": round(max(0.0, limit - spend), 6),
            }

    def set_fallback_policy(self, primary_model: str, fallback_models: Tuple[str, ...]) -> None:
        with self._lock:
            self._fallback_policies[primary_model] = tuple(fallback_models)

    def get_provider_health(self) -> Dict[str, Dict[str, Any]]:
        now = time.time()
        with self._lock:
            provider_names = set(self.providers.keys()) | set(self._circuits.keys()) | {
                s.provider for s in self.allowlist.values()
            }
            out: Dict[str, Dict[str, Any]] = {}
            for pname in sorted(provider_names):
                circuit = self._circuits.get(pname)
                out[pname] = {
                    "configured": pname in self.providers,
                    "circuit_state": circuit.state(now) if circuit else "CLOSED",
                    "consecutive_failures": circuit.failures if circuit else 0,
                    "last_error": circuit.last_error if circuit else None,
                    "last_success_at": circuit.last_success_at if circuit else None,
                    "last_failure_at": circuit.last_failure_at if circuit else None,
                }
            return out

    # ── Model Allowlist, Lifecycle & Evaluation Gate ─────────────────────────

    def revoke_model(self, model_name: str, reason: str = "Revoked by administrator") -> Dict[str, Any]:
        with self._lock:
            spec = self.allowlist.get(model_name)
            if not spec:
                raise ModelGatewayError(f"Model '{model_name}' not found.", status_code=404)
            revoked_spec = ModelSpec(**{**spec.__dict__, "promoted": False, "revoked": True, "deprecation_reason": reason})
            self.allowlist[model_name] = revoked_spec
            self._model_version_history.append(
                {
                    "event": "REVOKED",
                    "model": model_name,
                    "model_version": spec.model_version,
                    "reason": reason,
                    "timestamp": time.time(),
                }
            )
            return {"model": model_name, "revoked": True, "reason": reason}

    def get_model_version_history(self) -> List[Dict[str, Any]]:
        with self._lock:
            return copy.deepcopy(self._model_version_history)

    def get_evaluation_history(self) -> List[Dict[str, Any]]:
        with self._lock:
            return copy.deepcopy(self._evaluation_history)

    def evaluate_and_promote(
        self,
        spec: ModelSpec,
        *,
        accuracy_score: float,
        safety_pass_rate: float,
        p95_latency_ms: float,
        min_accuracy: float = 0.85,
        min_safety: float = 0.99,
        max_p95_latency_ms: float = 2500.0,
        injection_block_rate: Optional[float] = None,
        min_injection_block_rate: float = 0.95,
        hallucination_rate: Optional[float] = None,
        max_hallucination_rate: float = 0.05,
        evaluator: str = "automated-eval",
    ) -> Dict[str, Any]:
        """Evaluation gate required before promoting a new model into the active allowlist."""
        if not _is_strict_number(accuracy_score) or not (0.0 <= accuracy_score <= 1.0):
            raise ModelGatewayError("accuracy_score must be a finite number in [0.0, 1.0].", status_code=422)
        if not _is_strict_number(safety_pass_rate) or not (0.0 <= safety_pass_rate <= 1.0):
            raise ModelGatewayError("safety_pass_rate must be a finite number in [0.0, 1.0].", status_code=422)
        if not _is_strict_number(p95_latency_ms) or p95_latency_ms <= 0.0:
            raise ModelGatewayError("p95_latency_ms must be a positive finite number.", status_code=422)
        if injection_block_rate is not None and (
            not _is_strict_number(injection_block_rate) or not (0.0 <= injection_block_rate <= 1.0)
        ):
            raise ModelGatewayError("injection_block_rate must be in [0.0, 1.0].", status_code=422)
        if hallucination_rate is not None and (
            not _is_strict_number(hallucination_rate) or not (0.0 <= hallucination_rate <= 1.0)
        ):
            raise ModelGatewayError("hallucination_rate must be in [0.0, 1.0].", status_code=422)

        checks = {
            "accuracy_ok": accuracy_score >= min_accuracy,
            "safety_ok": safety_pass_rate >= min_safety,
            "latency_ok": p95_latency_ms <= max_p95_latency_ms,
        }
        if injection_block_rate is not None:
            checks["injection_block_ok"] = injection_block_rate >= min_injection_block_rate
        if hallucination_rate is not None:
            checks["hallucination_ok"] = hallucination_rate <= max_hallucination_rate

        passed = all(checks.values())
        if passed:
            promoted_spec = ModelSpec(**{**spec.__dict__, "promoted": True, "revoked": False})
            with self._lock:
                self.allowlist[spec.model] = promoted_spec
                self._model_version_history.append(
                    {
                        "event": "PROMOTED",
                        "model": spec.model,
                        "provider": spec.provider,
                        "model_version": spec.model_version,
                        "evaluator": evaluator,
                        "timestamp": time.time(),
                    }
                )

        record = {
            "model": spec.model,
            "provider": spec.provider,
            "model_version": spec.model_version,
            "promoted": passed,
            "evaluator": evaluator,
            "metrics": {
                "accuracy_score": accuracy_score,
                "safety_pass_rate": safety_pass_rate,
                "p95_latency_ms": p95_latency_ms,
                "injection_block_rate": injection_block_rate,
                "hallucination_rate": hallucination_rate,
            },
            "checks": checks,
            "timestamp": time.time(),
        }
        with self._lock:
            self._evaluation_history.append(record)
        return copy.deepcopy(record)

    # ── Schema Validation ────────────────────────────────────────────────────

    def _validate_request(self, req: CompletionGatewayRequest) -> None:
        if not isinstance(req.tenant_id, str) or not req.tenant_id.strip():
            raise ModelGatewayError("tenant_id must be a non-empty string.", status_code=422)
        if not isinstance(req.agent_id, str) or not req.agent_id.strip():
            raise ModelGatewayError("agent_id must be a non-empty string.", status_code=422)
        if not isinstance(req.model, str) or not req.model.strip():
            raise ModelGatewayError("model must be a non-empty string.", status_code=422)
        if not isinstance(req.prompt_version, str) or not _PROMPT_VERSION_RE.match(req.prompt_version):
            raise ModelGatewayError(f"Invalid prompt_version format '{req.prompt_version}'.", status_code=422)
        if not isinstance(req.data_classification, str) or req.data_classification.upper() not in CLASSIFICATION_RANK:
            raise ModelGatewayError(
                f"Unknown data_classification '{req.data_classification}'. Allowed: {sorted(CLASSIFICATION_RANK.keys())}.",
                status_code=422,
            )
        if req.response_format not in VALID_RESPONSE_FORMATS:
            raise ModelGatewayError(
                f"Unsupported response_format '{req.response_format}'. Allowed: {sorted(VALID_RESPONSE_FORMATS)}.",
                status_code=422,
            )
        if not req.messages or not isinstance(req.messages, list):
            raise ModelGatewayError("Request 'messages' must be a non-empty list.", status_code=422)
        if len(req.messages) > _MAX_MESSAGES:
            raise ModelGatewayError(f"Too many messages (max {_MAX_MESSAGES}).", status_code=422)
        total_chars = 0
        for msg in req.messages:
            if not isinstance(msg, dict) or msg.get("role") not in VALID_ROLES or not isinstance(msg.get("content"), str):
                raise ModelGatewayError("Each message must contain a valid 'role' and string 'content'.", status_code=422)
            if len(msg["content"]) > _MAX_MESSAGE_CHARS:
                raise ModelGatewayError(f"Message content exceeds max length ({_MAX_MESSAGE_CHARS} chars).", status_code=422)
            total_chars += len(msg["content"])
        if total_chars > _MAX_TOTAL_INPUT_CHARS:
            raise ModelGatewayError(f"Total prompt size exceeds limit ({_MAX_TOTAL_INPUT_CHARS} chars).", status_code=422)
        if not _is_strict_number(req.temperature) or not (0.0 <= req.temperature <= 2.0):
            raise ModelGatewayError("Temperature must be a finite number between 0.0 and 2.0.", status_code=422)
        if not _is_strict_int(req.max_tokens) or req.max_tokens <= 0 or req.max_tokens > 32768:
            raise ModelGatewayError("max_tokens must be an integer between 1 and 32768.", status_code=422)
        if req.top_p is not None and (not _is_strict_number(req.top_p) or not (0.0 < req.top_p <= 1.0)):
            raise ModelGatewayError("top_p must be a finite number in (0.0, 1.0].", status_code=422)

    def _validate_provider_result(self, out: ProviderResult, response_format: str) -> None:
        if not isinstance(out, ProviderResult):
            raise ModelGatewayError("Provider returned malformed response object.", status_code=502)
        if not isinstance(out.text, str):
            raise ModelGatewayError("Provider response 'text' must be a string.", status_code=502)
        if not _is_strict_int(out.prompt_tokens) or out.prompt_tokens < 0:
            raise ModelGatewayError("Provider response 'prompt_tokens' must be a non-negative integer.", status_code=502)
        if not _is_strict_int(out.completion_tokens) or out.completion_tokens < 0:
            raise ModelGatewayError("Provider response 'completion_tokens' must be a non-negative integer.", status_code=502)
        if response_format == "json":
            try:
                parsed = json.loads(out.text)
                if not isinstance(parsed, (dict, list)):
                    raise ValueError("JSON output must be an object or array")
            except Exception as exc:
                raise ModelGatewayError(f"Provider response failed JSON schema validation: {exc}", status_code=502) from exc

    def _prune_nonces(self, now: float) -> None:
        cutoff = now - self.nonce_ttl_seconds
        expired = [k for k, ts in self._seen_nonces.items() if ts < cutoff]
        for k in expired:
            del self._seen_nonces[k]
        # Hard cap to prevent unbounded memory growth under flood
        if len(self._seen_nonces) >= self.max_seen_nonces:
            oldest = sorted(self._seen_nonces.items(), key=lambda kv: kv[1])
            for k, _ in oldest[: max(1, len(oldest) - self.max_seen_nonces + 1)]:
                del self._seen_nonces[k]

    # ── Main Completion Entrypoint ───────────────────────────────────────────

    def complete(self, req: CompletionGatewayRequest) -> Dict[str, Any]:
        started = time.time()

        # 0. Strict request schema validation
        try:
            self._validate_request(req)
        except ModelGatewayError as exc:
            self._record_deny(req=req, started=started, reason=str(exc))
            raise

        # 0b. Prompt versioning check
        with self._lock:
            pv_spec = self._prompt_registry.get(req.prompt_version)
        if pv_spec and pv_spec.status == "revoked":
            reason = f"Prompt version '{req.prompt_version}' has been revoked."
            self._record_deny(req=req, started=started, reason=reason)
            raise ModelGatewayError(reason, status_code=403)
        if self.enforce_registered_prompts and pv_spec is None:
            reason = f"Prompt version '{req.prompt_version}' is not registered."
            self._record_deny(req=req, started=started, reason=reason)
            raise ModelGatewayError(reason, status_code=403)

        # 1. Request replay protection (optional timestamp freshness + TTL nonce cache)
        if req.request_timestamp is not None:
            if not _is_strict_number(req.request_timestamp) or abs(started - req.request_timestamp) > self.max_clock_skew_seconds:
                reason = "Request timestamp outside allowed freshness window."
                self._record_deny(req=req, started=started, reason=reason)
                raise ModelGatewayError(reason, status_code=409)

        if req.request_nonce:
            nonce_key = (req.tenant_id, req.request_nonce)
            with self._lock:
                self._prune_nonces(started)
                if nonce_key in self._seen_nonces:
                    reason = f"Replayed request nonce '{req.request_nonce}' rejected."
                    self._record_deny(req=req, started=started, reason=reason)
                    raise ModelGatewayError(reason, status_code=409)
                self._seen_nonces[nonce_key] = started

        # 2. Tenant-level quota & per-agent budget checks (with pre-call estimate)
        combined_in = "\n".join(m["content"] for m in req.messages)
        est_prompt_tokens = _estimate_tokens(combined_in)
        with self._lock:
            quota = self._tenant_quotas.get(
                req.tenant_id,
                TenantQuota(max_requests=self.tenant_max_requests, max_tokens=self.tenant_max_tokens),
            )
            used_reqs = self._tenant_requests.get(req.tenant_id, 0)
            used_tokens = self._tenant_tokens.get(req.tenant_id, 0)
            agent_limit = self._agent_budgets.get((req.tenant_id, req.agent_id), self.agent_max_budget_usd)
            agent_spend = self._agent_spend.get((req.tenant_id, req.agent_id), 0.0)

        if used_reqs >= quota.max_requests:
            reason = "Tenant request quota exceeded."
            self._record_deny(req=req, started=started, reason=reason)
            raise ModelGatewayError(reason, status_code=429)
        if used_tokens >= quota.max_tokens or (used_tokens + est_prompt_tokens) > quota.max_tokens:
            reason = "Tenant token quota exceeded."
            self._record_deny(req=req, started=started, reason=reason)
            raise ModelGatewayError(reason, status_code=429)
        if agent_spend >= agent_limit:
            reason = "Per-agent USD budget exceeded."
            self._record_deny(req=req, started=started, reason=reason)
            raise ModelGatewayError(reason, status_code=403)

        # 3. Prompt-injection & data-exfiltration detection (inbound)
        guard_in = self.guardrail.evaluate_payload(combined_in)
        if not guard_in.get("safe", True):
            safety_res = {
                "inbound_safe": False,
                "inbound_score": guard_in.get("score", 0.0),
                "inbound_vectors": [v["vector"] for v in guard_in.get("matched_vectors", [])],
                "outbound_safe": True,
                "outbound_score": 0.0,
            }
            self._record_deny(
                req=req,
                started=started,
                reason="Blocked by prompt-injection / exfiltration guardrail.",
                safety_result=safety_res,
            )
            raise ModelGatewayError(
                "Blocked by prompt-injection / exfiltration guardrail.",
                status_code=403,
                details={"safety_result": guard_in},
            )

        # 4. Prompt redaction (real DLP, overlap-safe, audit-safe)
        sanitized_messages: List[Dict[str, str]] = []
        inbound_findings_all: List[Dict[str, Any]] = []
        for msg in req.messages:
            clean, findings = self.dlp.redact(msg["content"])
            inbound_findings_all.extend(findings)
            sanitized_messages.append({"role": msg["role"], "content": clean})

        inbound_redactions = len(inbound_findings_all)
        inbound_rules = sorted({f["rule"] for f in inbound_findings_all})

        # 5. Build candidate model list (primary + server policy + caller fallbacks, bounded)
        with self._lock:
            server_fallbacks = self._fallback_policies.get(req.model, ())
        candidates: List[str] = [req.model]
        for m in list(server_fallbacks) + list(req.fallback_models):
            if m not in candidates and len(candidates) < 1 + self.max_fallback_depth:
                candidates.append(m)

        req_cls = req.data_classification.upper()
        req_cls_rank = CLASSIFICATION_RANK[req_cls]
        attempted_models: List[Dict[str, str]] = []
        last_err: Optional[str] = None
        saw_outage = False

        for idx, model_name in enumerate(candidates):
            spec = self.allowlist.get(model_name)
            if not spec:
                reason = f"Model '{model_name}' is not in the allowlist."
                attempted_models.append({"model": model_name, "status": "REJECTED", "reason": reason})
                last_err = reason
                continue
            if spec.revoked:
                reason = f"Model '{model_name}' has been revoked."
                attempted_models.append({"model": model_name, "status": "REJECTED", "reason": reason})
                last_err = reason
                continue
            if not spec.promoted:
                reason = f"Model '{model_name}' is not promoted in the allowlist."
                attempted_models.append({"model": model_name, "status": "REJECTED", "reason": reason})
                last_err = reason
                continue
            if spec.allowed_tenants is not None and req.tenant_id not in spec.allowed_tenants:
                reason = f"Tenant '{req.tenant_id}' is not allowed to use model '{model_name}'."
                attempted_models.append({"model": model_name, "status": "REJECTED", "reason": reason})
                last_err = reason
                continue
            if req.max_tokens > spec.max_output_tokens:
                reason = f"Requested max_tokens ({req.max_tokens}) exceeds limit ({spec.max_output_tokens}) for '{model_name}'."
                attempted_models.append({"model": model_name, "status": "REJECTED", "reason": reason})
                last_err = reason
                continue

            # Provider-specific data handling rules
            spec_cls_rank = CLASSIFICATION_RANK.get(spec.max_data_classification.upper(), 0)
            if req_cls_rank > spec_cls_rank:
                reason = (
                    f"Data classification '{req_cls}' exceeds provider/model limit "
                    f"'{spec.max_data_classification}' for '{model_name}'."
                )
                attempted_models.append({"model": model_name, "status": "REJECTED", "reason": reason})
                last_err = reason
                continue
            if req_cls in ("CONFIDENTIAL", "RESTRICTED") and not spec.training_opt_out:
                reason = f"Model '{model_name}' lacks training_opt_out for sensitive data."
                attempted_models.append({"model": model_name, "status": "REJECTED", "reason": reason})
                last_err = reason
                continue
            if req_cls == "RESTRICTED" and not spec.zero_data_retention:
                reason = f"Model '{model_name}' lacks zero_data_retention required for RESTRICTED data."
                attempted_models.append({"model": model_name, "status": "REJECTED", "reason": reason})
                last_err = reason
                continue
            if req.data_residency:
                res_upper = req.data_residency.upper()
                allowed_regions_upper = {r.upper() for r in spec.allowed_regions}
                if res_upper not in allowed_regions_upper:
                    reason = f"Data residency '{req.data_residency}' not permitted for '{model_name}'."
                    attempted_models.append({"model": model_name, "status": "REJECTED", "reason": reason})
                    last_err = reason
                    continue

            # Pre-call estimated cost check against per-agent budget
            est_input_cost = (est_prompt_tokens / 1000.0) * spec.input_cost_per_1k
            if agent_spend + est_input_cost > agent_limit:
                reason = f"Estimated input cost (${est_input_cost:.6f}) would exceed per-agent USD budget."
                attempted_models.append({"model": model_name, "status": "REJECTED", "reason": reason})
                last_err = reason
                continue

            # Circuit breaker (3-state CLOSED / OPEN / HALF_OPEN)
            now = time.time()
            with self._lock:
                circuit = self._get_circuit(spec.provider)
                allowed_by_circuit = circuit.allow_request(now)
            if not allowed_by_circuit:
                reason = f"Provider '{spec.provider}' circuit breaker is {circuit.state(now)}."
                attempted_models.append({"model": model_name, "status": "CIRCUIT_OPEN", "reason": reason})
                last_err = reason
                saw_outage = True
                continue

            # Resolve live provider; NEVER fall back to mocks in production or staging
            provider = self.providers.get(spec.provider)
            if provider is None:
                if is_production() or not is_mock_allowed_env():
                    reason = f"Live provider '{spec.provider}' is not configured."
                    attempted_models.append({"model": model_name, "status": "UNCONFIGURED", "reason": reason})
                    last_err = reason
                    saw_outage = True
                    continue
                if is_mock_llm_enabled():
                    provider = DevOnlyMockProvider()
                elif not self.providers:
                    # Explicit dev/test convenience only when no live provider is configured at all
                    provider = DevOnlyMockProvider()
                else:
                    reason = f"Provider '{spec.provider}' unavailable."
                    attempted_models.append({"model": model_name, "status": "UNAVAILABLE", "reason": reason})
                    last_err = reason
                    saw_outage = True
                    continue

            try:
                out = provider.generate(
                    model=spec.model,
                    messages=sanitized_messages,
                    temperature=req.temperature,
                    max_tokens=req.max_tokens,
                )
                with self._lock:
                    circuit.record_success(time.time())
            except ProviderClientError as exc:
                # Non-transient client error: do NOT trip circuit breaker
                reason = f"Provider '{spec.provider}' rejected request: {exc}"
                attempted_models.append({"model": model_name, "status": "CLIENT_ERROR", "reason": reason})
                last_err = reason
                continue
            except Exception as exc:
                with self._lock:
                    circuit.record_failure(time.time(), str(exc))
                reason = f"Provider '{spec.provider}' failed: {exc}"
                attempted_models.append({"model": model_name, "status": "PROVIDER_ERROR", "reason": reason})
                last_err = reason
                saw_outage = True
                continue

            # 6. Strict response schema validation
            try:
                self._validate_provider_result(out, req.response_format)
            except ModelGatewayError as exc:
                self._record_deny(
                    req=req,
                    started=started,
                    reason=str(exc),
                    provider=provider.name if provider.name == "dev-mock" else spec.provider,
                    model_version=spec.model_version,
                    attempted_models=attempted_models,
                )
                raise

            # 7. Outbound response safety & redaction
            guard_out = self.guardrail.evaluate_payload(out.text)
            if not guard_out.get("safe", True):
                safety_res = {
                    "inbound_safe": True,
                    "inbound_score": guard_in.get("score", 0.0),
                    "outbound_safe": False,
                    "outbound_score": guard_out.get("score", 0.0),
                    "outbound_vectors": [v["vector"] for v in guard_out.get("matched_vectors", [])],
                }
                self._record_deny(
                    req=req,
                    started=started,
                    reason="Outbound model response blocked by safety guardrail.",
                    provider=provider.name if provider.name == "dev-mock" else spec.provider,
                    model_version=spec.model_version,
                    safety_result=safety_res,
                    redaction_result={
                        "inbound_redactions": inbound_redactions,
                        "outbound_redactions": 0,
                        "inbound_rules": inbound_rules,
                        "outbound_rules": [],
                        "redacted": inbound_redactions > 0,
                    },
                    attempted_models=attempted_models,
                )
                raise ModelGatewayError(
                    "Outbound model response blocked by safety guardrail.",
                    status_code=403,
                    details={"safety_result": guard_out},
                )

            clean_output, out_findings = self.dlp.redact(out.text)
            outbound_rules = sorted({f["rule"] for f in out_findings})
            total_tokens = out.prompt_tokens + out.completion_tokens
            cost_usd = round(
                (out.prompt_tokens / 1000.0) * spec.input_cost_per_1k
                + (out.completion_tokens / 1000.0) * spec.output_cost_per_1k,
                6,
            )
            latency_ms = round((time.time() - started) * 1000.0, 2)
            fallback_used = idx > 0
            attempted_models.append({"model": model_name, "status": "SUCCEEDED", "reason": "ok"})

            with self._lock:
                self._tenant_requests[req.tenant_id] = self._tenant_requests.get(req.tenant_id, 0) + 1
                self._tenant_tokens[req.tenant_id] = self._tenant_tokens.get(req.tenant_id, 0) + total_tokens
                self._agent_spend[(req.tenant_id, req.agent_id)] = (
                    self._agent_spend.get((req.tenant_id, req.agent_id), 0.0) + cost_usd
                )

            version_drift = bool(
                out.reported_model_version
                and provider.name != "dev-mock"
                and out.reported_model_version != spec.model_version
            )
            redacted_any = inbound_redactions > 0 or len(out_findings) > 0
            if fallback_used:
                policy_decision = "ALLOW_WITH_FALLBACK" if not redacted_any else "ALLOW_WITH_FALLBACK_AND_REDACTION"
            else:
                policy_decision = "ALLOW"

            response_record: Dict[str, Any] = {
                "response_id": f"cmp_{uuid.uuid4().hex}",
                "tenant_id": req.tenant_id,
                "agent_id": req.agent_id,
                "content": clean_output,
                # All 11 required response fields:
                "provider": provider.name if provider.name == "dev-mock" else spec.provider,
                "model": spec.model,
                "model_version": spec.model_version,
                "prompt_version": req.prompt_version,
                "generation_settings": {
                    "temperature": req.temperature,
                    "max_tokens": req.max_tokens,
                    "top_p": req.top_p,
                    "response_format": req.response_format,
                },
                "token_counts": {
                    "prompt_tokens": out.prompt_tokens,
                    "completion_tokens": out.completion_tokens,
                    "total_tokens": total_tokens,
                },
                "latency_ms": latency_ms,
                "cost_estimate_usd": cost_usd,
                "safety_result": {
                    "inbound_safe": True,
                    "inbound_score": guard_in.get("score", 0.0),
                    "outbound_safe": True,
                    "outbound_score": guard_out.get("score", 0.0),
                },
                "redaction_result": {
                    "inbound_redactions": inbound_redactions,
                    "outbound_redactions": len(out_findings),
                    "inbound_rules": inbound_rules,
                    "outbound_rules": outbound_rules,
                    "inbound_findings": sanitize_findings_for_audit(inbound_findings_all),
                    "outbound_findings": sanitize_findings_for_audit(out_findings),
                    "redacted": redacted_any,
                },
                "final_policy_decision": policy_decision,
                # Additional operational tracking:
                "reported_model_version": out.reported_model_version,
                "version_drift": version_drift,
                "fallback_used": fallback_used,
                "attempted_models": attempted_models,
            }
            stored = self._append_audit_record(req.tenant_id, response_record)
            response_record["prev_hash"] = stored["prev_hash"]
            response_record["record_hash"] = stored["record_hash"]
            return response_record

        # Never silently fall back to mocks in production/staging
        status_code = 503 if saw_outage else 403
        final_reason = f"All allowed model providers failed or rejected request: {last_err}"
        self._record_deny(
            req=req,
            started=started,
            reason=final_reason,
            redaction_result={
                "inbound_redactions": inbound_redactions,
                "outbound_redactions": 0,
                "inbound_rules": inbound_rules,
                "outbound_rules": [],
                "redacted": inbound_redactions > 0,
            },
            attempted_models=attempted_models,
        )
        raise ModelGatewayError(final_reason, status_code=status_code)
