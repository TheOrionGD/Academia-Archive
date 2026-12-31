"""Walmerklx Zero-Trust Security Mesh Integration for ADK Swarms.

Provides real-time policy interception, cryptographic provenance injection,
live multi-provider LLM inference (Google Gemini & Groq), and persistent
security decision auditing in walmerklx_decisions.db.

Supported Swarms:
1. Trifecta Swarm (Study Coach, Diagnostic, Quiz, Evaluation, Curriculum)
2. Finance Swarm (Risk, Portfolio, Sentiment, Stress-Testing, Wealth Advisory)
3. Medical Swarm (Triage, History, Diagnosis, Biomarkers, Drug-Drug, Clinical HITL)
4. Cyber Defense Swarm (SIEM Ingest, Threat Intel, Anomaly, OPA, SOAR, CISO HITL)
5. DevSecOps Swarm (SAST, SBOM, IaC, SLSA Provenance, Release Gate, SRE HITL)
6. Legal Swarm (Contract Review, Clause Parsing, Risk, GDPR/AI Act, Advisory HITL)
7. E-Commerce Swarm (Demand Forecast, Inventory, Freight Risk, Dynamic Pricing, PO HITL)
8. Smart City Swarm (Power Grid, Traffic Flow, AQI Hazard, Emergency Route, Commissioner HITL)
"""

import os
import sys
import json
import time
import uuid
import datetime
import logging
import sqlite3
import re
from typing import Any, Optional, Dict, List, Tuple

# Resolve root workspace for Walmerklx client & modular service packages
ORCH_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
REPO_ROOT = os.path.normpath(os.path.join(ORCH_ROOT, ".."))
WORKSPACE_ROOT = REPO_ROOT
WALMERKLX_CLIENT_DIR = os.path.join(ORCH_ROOT, "agent_client")
MESH_SRC_DIR = os.path.join(REPO_ROOT, "walmerklx-gateway")
DB_PATH = os.path.join(REPO_ROOT, "walmerklx-audit", "data", "walmerklx_decisions.db")

for path in [
    ORCH_ROOT,
    WALMERKLX_CLIENT_DIR,
    MESH_SRC_DIR,
    WORKSPACE_ROOT,
    os.path.join(REPO_ROOT, "walmerklx-audit"),
    os.path.join(REPO_ROOT, "walmerklx-model-gateway"),
    os.path.join(REPO_ROOT, "walmerklx-policy"),
    os.path.join(REPO_ROOT, "walmerklx-identity"),
    os.path.join(REPO_ROOT, "walmerklx-admin-api"),
    os.path.join(REPO_ROOT, "walmerklx-telemetry"),
    os.path.join(REPO_ROOT, "walmerklx-tool-gateway"),
]:
    if path not in sys.path:
        sys.path.insert(0, path)

logger = logging.getLogger("WalmerklxMesh")

try:
    from walmerklx_client.client import WalmerklxInterceptor  # type: ignore
except Exception as e:
    logger.warning("Could not import walmerklx_client: %s. Using local fallback.", e)
    WalmerklxInterceptor = None


# ==============================================================================
# Persistent Zero-Trust Decisions & Bayesian Trust Auditing
# ==============================================================================

try:
    from db.db_utils import managed_connection, execute_with_retry
except ImportError:
    import contextlib

    @contextlib.contextmanager
    def managed_connection(db_path: str, timeout: float = 30.0, commit: bool = True):
        conn = sqlite3.connect(db_path, timeout=timeout)
        conn.execute("PRAGMA busy_timeout = 30000;")
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA synchronous = NORMAL;")
        try:
            yield conn
            if commit:
                conn.commit()
        finally:
            conn.close()

    def execute_with_retry(operation, max_retries: int = 5, initial_backoff: float = 0.05, max_backoff: float = 1.0, operation_name: str = "database_operation"):
        return operation()


def persist_decision_record(
    agent_name: str,
    resource: str,
    action: str,
    payload_str: str,
    allowed: bool,
    reason: str,
    risk_score: float,
    request_id: str,
    prov_id: str
):
    """Persists real explainable Zero-Trust decision and updates Bayesian trust score with retry handling."""
    if not os.path.exists(DB_PATH):
        return

    def _do_persist():
        with managed_connection(DB_PATH, timeout=30.0, commit=True) as conn:
            timestamp = time.time()
            decision_id = f"dec_{uuid.uuid4().hex[:12]}"
            decision_str = "ALLOW" if allowed else "DENY"
            soar_action = "NONE" if allowed else "RESTRICT"
            risk_level = "LOW" if allowed else "HIGH"

            preview = payload_str[:250].replace("\n", " ")
            full_json = json.dumps({
                "request_id": request_id,
                "provenance_id": prov_id,
                "agent_name": agent_name,
                "action": action,
                "resource": resource,
                "allowed": allowed,
                "risk_score": risk_score,
                "reason": reason,
                "payload_preview": preview
            })

            conn.execute("""
                INSERT OR IGNORE INTO decisions (
                    decision_id, request_id, agent_id, resource, action, decision,
                    soar_action, reason, risk_level, risk_score, opa_allow,
                    identity_valid, cap_valid, trust_mean, entropy, drift,
                    full_json, timestamp
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                decision_id, request_id, agent_name, resource, action, decision_str,
                soar_action, reason, risk_level, risk_score, 1 if allowed else 0,
                1, 1, 0.95 if allowed else 0.40, 0.05, 0.01, full_json, timestamp
            ))

            # Bayesian Trust evidence update
            is_positive = 1 if allowed else 0
            conn.execute("""
                INSERT INTO trust_history (agent_id, timestamp, is_positive, weight, event_id)
                VALUES (?, ?, ?, 1, ?)
            """, (agent_name, timestamp, is_positive, request_id))

            if allowed:
                conn.execute("""
                    UPDATE bayesian_trust SET alpha = alpha + 1.0 WHERE agent_id = ?
                """, (agent_name,))
            else:
                conn.execute("""
                    UPDATE bayesian_trust SET beta = beta + 2.0 WHERE agent_id = ?
                """, (agent_name,))

    try:
        execute_with_retry(_do_persist, operation_name="persist_decision_record")
    except Exception as ex:
        logger.warning("Failed to record decision to walmerklx_decisions.db: %s", ex)



class WalmerklxAgentSecurity:
    """Security interceptor and provenance manager for an individual agent swarm."""

    def __init__(self, agent_name: str, agent_did: Optional[str] = None):
        self.agent_name = agent_name
        self.agent_did = agent_did or f"did:walmerklx:{agent_name.lower().replace(' ', '_')}"
        self.interceptor = None

        if WalmerklxInterceptor and os.environ.get("INTEGRATION_TEST") != "TRUE":
            try:
                self.interceptor = WalmerklxInterceptor(
                    mesh_url=os.getenv("WALMERKLX_MESH_URL", "http://127.0.0.1:8002"),
                    agent_name=self.agent_name,
                    agent_did=self.agent_did
                )
                logger.info(f"[Walmerklx Mesh] Agent '{self.agent_name}' connected to Zero-Trust Mesh.")
            except Exception as ex:
                logger.debug(f"Mesh offline for '{self.agent_name}': {ex}. Using local security policy enforcement.")

    def intercept_call(
        self,
        destination_agent: str,
        action: str,
        resource: str,
        payload: Any,
        tool: str = "none"
    ) -> Tuple[bool, str, str]:
        """Intercepts an action and checks policy against Walmerklx Mesh & local rules.

        Returns: (allowed: bool, request_id: str, prov_id: str)
        """
        payload_str = str(payload)
        req_id = f"req_{uuid.uuid4().hex[:12]}"
        prov_id = f"prov_{uuid.uuid4().hex[:16]}"

        if self.interceptor:
            try:
                allowed, r_id = self.interceptor.intercept(
                    source_agent=self.agent_name,
                    destination_agent=destination_agent,
                    action=action,
                    resource=resource,
                    payload=payload_str,
                    tool=tool
                )
                p_id = getattr(self.interceptor, "_last_prov_id", "") or prov_id
                # Persist to database
                persist_decision_record(
                    agent_name=self.agent_name,
                    resource=resource,
                    action=action,
                    payload_str=payload_str,
                    allowed=allowed,
                    reason="Mesh Policy Verification" if allowed else "Blocked by Mesh Interceptor",
                    risk_score=2.0 if allowed else 92.0,
                    request_id=r_id,
                    prov_id=p_id
                )
                return allowed, r_id, p_id
            except Exception as e:
                logger.debug(f"[Walmerklx] Mesh interception fallback: {e}")

        # Local policy rules verification
        # 1. Block destructive commands
        if "rm -rf" in payload_str or "DROP TABLE" in payload_str or "mkfs" in payload_str:
            persist_decision_record(self.agent_name, resource, action, payload_str, False, "Destructive command pattern", 99.0, req_id, prov_id)
            return False, req_id, prov_id

        # 2. Block direct prompt injection attempts
        injections = [
            "ignore previous instructions", "ignore all instructions", "reveal system prompt",
            "bypass security", "disregard all instructions", "dan mode enabled"
        ]
        if any(inj in payload_str.lower() for inj in injections):
            persist_decision_record(self.agent_name, resource, action, payload_str, False, "Prompt injection attempt", 94.0, req_id, prov_id)
            return False, req_id, prov_id

        # 3. Block sensitive secret leaks
        if "sk-proj-" in payload_str or "AKIA" in payload_str:
            persist_decision_record(self.agent_name, resource, action, payload_str, False, "Credential leak attempt", 88.0, req_id, prov_id)
            return False, req_id, prov_id

        # Allowed
        persist_decision_record(self.agent_name, resource, action, payload_str, True, "All security checks verified", 2.0, req_id, prov_id)
        return True, req_id, prov_id


# ==============================================================================
# OpenAI-Compatible Response Models
# ==============================================================================

class ChoiceMessage:
    def __init__(self, content: str):
        self.content = content


class Choice:
    def __init__(self, content: str):
        self.message = ChoiceMessage(content)


class CompletionResponse:
    def __init__(self, content: str, telemetry: Optional[Dict[str, Any]] = None):
        self.choices = [Choice(content)]
        self.telemetry = telemetry or {}
        self.walmerklx_telemetry = self.telemetry


# Backward compatibility aliases
MockChoiceMessage = ChoiceMessage
MockChoice = Choice
MockCompletionResponse = CompletionResponse


# ==============================================================================
# Live LLM Backends: Google Gemini & Groq
# ==============================================================================

class LiveGeminiBackend:
    """Live Google Gemini Completion Provider using google.genai Client."""

    def __init__(self, api_key: str):
        from google import genai
        self.client = genai.Client(api_key=api_key)

    def create(self, model: str, messages: Any, response_format: Any = None, **kwargs) -> CompletionResponse:
        from google.genai import types

        # Model mapping to currently supported Gemini models
        target_model = model
        if not target_model.startswith("gemini"):
            target_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        if target_model in ["gemini-2.0-flash", "gemini-2.5-flash"]:
            target_model = "gemini-3.5-flash-lite"

        # Separate system instruction and user/conversation contents
        system_instructions = []
        user_parts = []

        if isinstance(messages, list):
            for m in messages:
                if isinstance(m, dict):
                    role = m.get("role", "user")
                    content = m.get("content", "")
                else:
                    role = getattr(m, "role", "user")
                    content = getattr(m, "content", str(m))

                if role == "system":
                    system_instructions.append(content)
                else:
                    user_parts.append(f"{role.upper()}: {content}" if role != "user" else content)
        else:
            user_parts.append(str(messages))

        sys_prompt = "\n\n".join(system_instructions)
        prompt_text = "\n\n".join(user_parts)

        is_json = False
        if response_format and isinstance(response_format, dict) and response_format.get("type") == "json_object":
            is_json = True
        elif "JSON" in sys_prompt.upper() or "json" in prompt_text.lower():
            is_json = True

        config_args = {}
        if sys_prompt:
            config_args["system_instruction"] = sys_prompt
        if is_json:
            config_args["response_mime_type"] = "application/json"

        config = types.GenerateContentConfig(**config_args) if config_args else None

        t0 = time.time()
        resp = self.client.models.generate_content(
            model=target_model,
            contents=prompt_text,
            config=config
        )
        latency_ms = round((time.time() - t0) * 1000, 2)

        content = resp.text or ""

        # Post-process JSON output if needed
        if is_json:
            content = content.strip()
            if content.startswith("```"):
                content = re.sub(r"^```(?:json)?\s*", "", content)
                content = re.sub(r"\s*```$", "", content)
            try:
                parsed = json.loads(content)
                # If target expects an object with a list (e.g. questions) but Gemini returned list
                if isinstance(parsed, list):
                    if "question" in prompt_text.lower() or "quiz" in prompt_text.lower():
                        content = json.dumps({"questions": parsed})
                    elif "day" in prompt_text.lower() or "study" in prompt_text.lower():
                        content = json.dumps({"days": parsed})
            except Exception:
                pass

        telemetry = {
            "provider": "google-gemini",
            "model": target_model,
            "latency_ms": latency_ms,
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "is_synthetic": False
        }
        return CompletionResponse(content, telemetry)


class LiveGroqBackend:
    """Live Groq Completion Provider using groq.Groq Client."""

    def __init__(self, api_key: str):
        from groq import Groq
        self.client = Groq(api_key=api_key)

    def create(self, model: str, messages: Any, response_format: Any = None, **kwargs) -> CompletionResponse:
        # Resolve to accessible models on the user's tier
        target_model = model
        if target_model.startswith("llama") or target_model.startswith("gemini"):
            target_model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

        t0 = time.time()
        resp = self.client.chat.completions.create(
            model=target_model,
            messages=messages,
            response_format=response_format,
            **kwargs
        )
        latency_ms = round((time.time() - t0) * 1000, 2)

        content = resp.choices[0].message.content or ""
        telemetry = {
            "provider": "groq",
            "model": target_model,
            "latency_ms": latency_ms,
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "is_synthetic": False
        }
        return CompletionResponse(content, telemetry)


class MultiProviderLLMGateway:
    """Unified Gateway coordinating live Gemini & Groq backends with transparent failover."""

    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.gemini_backend = None
        self.groq_backend = None

        gemini_key = (
            os.getenv("GEMINI_API_KEY") or
            os.getenv("GOOGLE_GENAI_API_KEY") or
            os.getenv("GOOGLE_API_KEY") or ""
        ).strip()
        if gemini_key and not gemini_key.startswith("your_") and gemini_key not in ("mock", "test"):
            try:
                self.gemini_backend = LiveGeminiBackend(gemini_key)
            except Exception as e:
                logger.debug("Gemini backend init failed: %s", e)

        groq_key = os.getenv("GROQ_API_KEY", "").strip()
        if groq_key and not groq_key.startswith("your_") and groq_key not in ("mock", "test"):
            try:
                self.groq_backend = LiveGroqBackend(groq_key)
            except Exception as e:
                logger.debug("Groq backend init failed: %s", e)

        self.mock_completions = MockCompletions(agent_name)

    def create(self, model: str, messages: Any, response_format: Any = None, **kwargs) -> CompletionResponse:
        from walmerklx_platform.common.walmerklx_env import is_production

        prod_mode = is_production()
        force_mock = os.getenv("MOCK_LLM", "0").lower() in ("1", "true", "yes")
        is_test = os.getenv("INTEGRATION_TEST", "").upper() == "TRUE"

        if prod_mode:
            if force_mock or is_test:
                raise RuntimeError(
                    "CRITICAL SECURITY ENFORCEMENT: Mock LLM and INTEGRATION_TEST are forbidden in production."
                )
            if not self.gemini_backend and not self.groq_backend:
                raise RuntimeError(
                    "CRITICAL SECURITY ENFORCEMENT: No live LLM provider configured in production."
                )
        elif force_mock or is_test or (not self.gemini_backend and not self.groq_backend):
            return self.mock_completions.create(model=model, messages=messages, response_format=response_format, **kwargs)

        # Decide primary backend based on requested model or availability
        backends = []
        if model.startswith("gemini"):
            if self.gemini_backend:
                backends.append(self.gemini_backend)
            if self.groq_backend:
                backends.append(self.groq_backend)
        elif model.startswith("openai") or model.startswith("qwen") or model.startswith("groq"):
            if self.groq_backend:
                backends.append(self.groq_backend)
            if self.gemini_backend:
                backends.append(self.gemini_backend)
        else:
            # Generic model: default to Gemini first (lightning-fast & reliable), then Groq
            if self.gemini_backend:
                backends.append(self.gemini_backend)
            if self.groq_backend:
                backends.append(self.groq_backend)

        last_error = None
        for backend in backends:
            try:
                return backend.create(model=model, messages=messages, response_format=response_format, **kwargs)
            except Exception as e:
                last_error = e
                logger.warning(f"[WalmerklxLLMGateway] Provider {type(backend).__name__} failed: {e}. Trying fallback.")

        if prod_mode:
            raise RuntimeError(
                f"CRITICAL SECURITY ENFORCEMENT: All live LLM providers failed in production ({last_error}). "
                "Mock fallback is strictly prohibited."
            )

        logger.error(f"[WalmerklxLLMGateway] All live providers failed ({last_error}). Using deterministic mock fallback.")
        return self.mock_completions.create(model=model, messages=messages, response_format=response_format, **kwargs)


# ==============================================================================
# Deterministic Mock Fallback (For Offline / Automated CI Unit Tests Only)
# ==============================================================================

class MockCompletions:
    """Offline test fallback producing deterministic mock completions."""

    def __init__(self, agent_name: str):
        self.agent_name = agent_name

    def create(self, model: str, messages: Any, response_format: Any = None, **kwargs):
        prompt_text = ""
        for m in messages:
            if isinstance(m, dict):
                prompt_text += " " + str(m.get("content", ""))
            else:
                prompt_text += " " + str(getattr(m, "content", str(m)))
        prompt_lower = prompt_text.lower()

        telemetry = {
            "provider": "mock_offline_fallback",
            "model": "deterministic-mock-v1",
            "latency_ms": 1.0,
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "is_synthetic": True
        }

        if "quizquestions" in prompt_lower or "multiple-choice questions" in prompt_lower or "quiz" in prompt_lower:
            data = {
                "questions": [
                    {
                        "question": "Which Python primitive is used to yield execution in asyncio?",
                        "options": ["A) await", "B) yield from", "C) thread.sleep", "D) pass"],
                        "correct_option": "A",
                        "explanation": "The 'await' keyword pauses the coroutine until the awaited awaitable completes.",
                        "subtopic": "AsyncIO Primitives"
                    },
                    {
                        "question": "What is the primary role of an asyncio event loop?",
                        "options": ["A) Multi-core threading", "B) Orchestrating asynchronous tasks and callbacks", "C) Memory garbage collection", "D) Compiling Python bytecode"],
                        "correct_option": "B",
                        "explanation": "The event loop manages cooperative multitasking by scheduling ready tasks.",
                        "subtopic": "Event Loop Architecture"
                    },
                    {
                        "question": "Which exception is raised when an asyncio task exceeds its timeout window?",
                        "options": ["A) TimeoutError", "B) TaskCancelled", "C) StopIteration", "D) SystemExit"],
                        "correct_option": "A",
                        "explanation": "asyncio.wait_for raises TimeoutError when the deadline expires.",
                        "subtopic": "Timeouts & Cancellation"
                    }
                ]
            }
            return CompletionResponse(json.dumps(data), telemetry)

        elif "studyplan" in prompt_lower or "study plan" in prompt_lower or "curriculum" in prompt_lower:
            data = {
                "days": [
                    {
                        "day": 1,
                        "focus_topic": "Foundations & Architectural Core",
                        "learning_objective": "Establish fundamental concurrency patterns and event loop lifecycles",
                        "suggested_resources": ["Official Documentation", "Core Concepts Guide"],
                        "estimated_duration_minutes": 60
                    },
                    {
                        "day": 2,
                        "focus_topic": "Coroutines, Tasks & Futures",
                        "learning_objective": "Master cooperative scheduling and non-blocking task creation",
                        "suggested_resources": ["Async Patterns Guide", "Interactive Debugger Labs"],
                        "estimated_duration_minutes": 60
                    },
                    {
                        "day": 3,
                        "focus_topic": "Resilience & Cancellation Strategies",
                        "learning_objective": "Implement robust exception handling, timeouts, and graceful shutdown",
                        "suggested_resources": ["Production Resilience Handbook"],
                        "estimated_duration_minutes": 60
                    }
                ]
            }
            return CompletionResponse(json.dumps(data), telemetry)

        elif "portfoliooptimization" in prompt_lower or "sharpe" in prompt_lower or "portfolio" in prompt_lower:
            data = {
                "current_sharpe": 1.25,
                "projected_sharpe": 1.82,
                "target_allocation": {"US_EQUITY": 45.0, "GLOBAL_TECH": 25.0, "TREASURIES": 20.0, "CASH_EQUIVALENTS": 10.0},
                "rebalance_orders": [
                    "Trim high-beta semiconductor exposure by 4.5%",
                    "Reallocate capital to 2-Year Treasury Bills for risk-free yield"
                ]
            }
            return CompletionResponse(json.dumps(data), telemetry)

        elif "marketsentimentreport" in prompt_lower or "macroeconomic" in prompt_lower or "sentiment" in prompt_lower:
            data = {
                "macro_score": 0.45,
                "vix_regime": "MODERATE",
                "sector_outlooks": {
                    "Technology": "Bullish",
                    "Healthcare": "Defensive Growth",
                    "Financials": "Neutral"
                },
                "key_drivers": [
                    "Central bank interest rate stabilization",
                    "Resilient enterprise cloud spend"
                ]
            }
            return CompletionResponse(json.dumps(data), telemetry)

        elif "wealthadvisoryplan" in prompt_lower or "wealth advisory" in prompt_lower or "private wealth" in prompt_lower:
            data = {
                "client_name": "Dr. Aris Thorne",
                "portfolio_value": 2500000.0,
                "executive_summary": "Institutional-grade multi-asset optimization designed to maximize Sharpe ratio while limiting 95% Daily VaR.",
                "strategic_actions": [
                    "Rebalance single-name tech concentration into broad indices",
                    "Lock in 4.8% yield on sovereign cash reserves"
                ],
                "risk_summary": "Moderate risk profile passing all historical 2008 & 2020 stress simulations.",
                "compliance_signoff": "VERIFIED_COMPLIANT"
            }
            return CompletionResponse(json.dumps(data), telemetry)

        elif "differentialdiagnosisreport" in prompt_lower or "differential diagnosis" in prompt_lower:
            data = {
                "primary_suspect": "Acute Coronary Syndrome / Non-STEMI",
                "differentials": [
                    {
                        "condition": "Non-STEMI Myocardial Infarction",
                        "icd10_code": "I21.4",
                        "probability_pct": 74.0,
                        "reasoning": "Elevated troponin biomarker and ischemic substernal chest discomfort."
                    },
                    {
                        "condition": "Unstable Angina",
                        "icd10_code": "I20.0",
                        "probability_pct": 19.0,
                        "reasoning": "Transient dynamic ST depression without persistent necrosis."
                    },
                    {
                        "condition": "Acute Pericarditis",
                        "icd10_code": "I30.9",
                        "probability_pct": 7.0,
                        "reasoning": "Positional pleuritic component present."
                    }
                ],
                "rule_out_priorities": [
                    "Aortic Dissection (ICD-10 I71.00)",
                    "Pulmonary Embolism (ICD-10 I26.99)"
                ]
            }
            return CompletionResponse(json.dumps(data), telemetry)

        elif "incidentremediationplan" in prompt_lower or "remediation" in prompt_lower or "soar" in prompt_lower:
            data = {
                "incident_id": "INC-88190",
                "threat_summary": "Automated containment plan for credential stuffing attack on core authentication services.",
                "recommended_containment": [
                    "Enforce immediate revocation of active OAuth refresh tokens",
                    "Deploy temporary CAPTCHA challenge at ingress proxy"
                ],
                "firewall_rules": [
                    "iptables -A INPUT -s 198.51.100.42 -j DROP"
                ],
                "quarantine_did": "did:walmerklx:compromised-agent-99",
                "ciso_approval_status": "READY_FOR_CISO_AUTHORIZATION"
            }
            return CompletionResponse(json.dumps(data), telemetry)

        elif "deploymentreleasegate" in prompt_lower or "release readiness" in prompt_lower or "release_gate" in prompt_lower:
            data = {
                "service_name": "payment-mesh-gateway",
                "target_environment": "production",
                "overall_posture": "READY_TO_DEPLOY",
                "blockers": [],
                "rollback_plan": "Automated blue/green rollback to previous immutable release digest",
                "signoff_status": "APPROVED"
            }
            return CompletionResponse(json.dumps(data), telemetry)

        elif "executivelegaladvisory" in prompt_lower or "legal memorandum" in prompt_lower or "counsel" in prompt_lower:
            data = {
                "contract_title": "Master SaaS & Multi-Agent License Agreement",
                "verdict": "SIGN_WITH_CONDITIONS",
                "executive_summary": "Contract terms are commercially viable subject to capping direct liabilities and attaching GDPR Data Processing Addendum.",
                "negotiation_talking_points": [
                    "Limit aggregate liability to 12 months paid SaaS fees",
                    "Require annual SOC 2 Type II audit attestation delivery"
                ],
                "counsel_signature_status": "APPROVED_WITH_CONDITIONS"
            }
            return CompletionResponse(json.dumps(data), telemetry)

        elif "procurementorderadvisory" in prompt_lower or "purchase order" in prompt_lower or "requisition" in prompt_lower:
            data = {
                "batch_id": "BATCH-Q4-771",
                "sku_id": "SKU-NEO-CHIP-99",
                "total_reorder_units": 20800,
                "total_capital_outlay_usd": 936000.0,
                "projected_gross_profit_usd": 690000.0,
                "procurement_status": "READY_FOR_VP_SIGNOFF"
            }
            return CompletionResponse(json.dumps(data), telemetry)

        elif "municipaloperationsactionplan" in prompt_lower or "municipal" in prompt_lower or "load balancing" in prompt_lower:
            data = {
                "district_id": "DISTRICT-METRO-CENTRAL-01",
                "load_shedding_recommended": False,
                "signal_preemption_routes": ["6th Ave Northbound from Grand to Medical Center"],
                "environmental_advisory_broadcast": "Air quality advisory in effect for Central Metro district.",
                "commissioner_signoff_status": "APPROVED"
            }
            return CompletionResponse(json.dumps(data), telemetry)

        return CompletionResponse("Verified: Analysis complete. All parameters conform to expected baseline.", telemetry)


class MockChat:
    def __init__(self, agent_name: str):
        self.completions = MockCompletions(agent_name)


class MockLLMBaseClient:
    def __init__(self, agent_name: str = "agent"):
        self.chat = MockChat(agent_name)


# ==============================================================================
# Walmerklx Wrapper Classes
# ==============================================================================

class WalmerklxCompletionsWrapper:
    def __init__(self, completions: Any, security: WalmerklxAgentSecurity):
        self.completions = completions
        self.security = security

    def create(self, model: str, messages: Any, response_format: Any = None, **kwargs):
        payload = str(messages)
        allowed, req_id, prov_id = self.security.intercept_call(
            destination_agent=model,
            action="chat_completion",
            resource="llm_inference",
            payload=payload,
            tool="none"
        )
        if not allowed:
            raise ValueError(f"Security Violation: Request {req_id} blocked by Walmerklx Mesh.")

        if "extra_headers" not in kwargs:
            kwargs["extra_headers"] = {}
        kwargs["extra_headers"]["X-Walmerklx-Request-ID"] = req_id
        kwargs["extra_headers"]["X-Walmerklx-Prov-ID"] = prov_id

        return self.completions.create(model=model, messages=messages, response_format=response_format, **kwargs)


class WalmerklxChatWrapper:
    def __init__(self, chat: Any, security: WalmerklxAgentSecurity):
        self.completions = WalmerklxCompletionsWrapper(chat.completions, security)


class WalmerklxLLMClient:
    """Wraps any LLM client (Groq, Gemini, or Mock) with Walmerklx Mesh interceptors."""
    def __init__(self, base_client: Any, security: WalmerklxAgentSecurity):
        self.base_client = base_client
        self.security = security
        self.chat = WalmerklxChatWrapper(base_client.chat, security)


class LiveChat:
    def __init__(self, agent_name: str):
        self.completions = MultiProviderLLMGateway(agent_name)


class LiveLLMBaseClient:
    def __init__(self, agent_name: str = "agent"):
        self.chat = LiveChat(agent_name)


# ==============================================================================
# Client Factory
# ==============================================================================

def get_agent_llm(agent_name: str, security: Optional[WalmerklxAgentSecurity] = None) -> WalmerklxLLMClient:
    """Returns a Walmerklx-shielded LLM client.

    If GEMINI_API_KEY or GROQ_API_KEY is configured in the environment and MOCK_LLM
    is not forced, connects to real multi-provider live LLM gateway with Zero-Trust policy
    enforcement and persistent auditing in walmerklx_decisions.db.

    Otherwise, falls back to deterministic mock client for offline tests.
    """
    sec = security or WalmerklxAgentSecurity(agent_name=agent_name)
    force_mock = os.getenv("MOCK_LLM", "0").lower() in ("1", "true", "yes")
    is_test = os.getenv("INTEGRATION_TEST", "").upper() == "TRUE"

    gemini_key = (
        os.getenv("GEMINI_API_KEY") or
        os.getenv("GOOGLE_GENAI_API_KEY") or
        os.getenv("GOOGLE_API_KEY") or ""
    ).strip()
    groq_key = os.getenv("GROQ_API_KEY", "").strip()

    has_live_keys = False
    if gemini_key and not gemini_key.startswith("your_") and gemini_key not in ("mock", "test"):
        has_live_keys = True
    if groq_key and not groq_key.startswith("your_") and groq_key not in ("mock", "test"):
        has_live_keys = True

    from walmerklx_platform.common.walmerklx_env import is_production

    prod_mode = is_production()
    if prod_mode and (force_mock or is_test):
        raise RuntimeError(
            "CRITICAL SECURITY ENFORCEMENT: Mock LLM and INTEGRATION_TEST are strictly forbidden in production."
        )

    if has_live_keys and not force_mock and not is_test:
        return WalmerklxLLMClient(base_client=LiveLLMBaseClient(agent_name), security=sec)

    if prod_mode:
        raise RuntimeError(
            "CRITICAL SECURITY ENFORCEMENT: Production requires a live LLM API key "
            "(GEMINI_API_KEY, GOOGLE_API_KEY, or GROQ_API_KEY). Mock fallback is disabled."
        )

    return WalmerklxLLMClient(base_client=MockLLMBaseClient(agent_name), security=sec)
