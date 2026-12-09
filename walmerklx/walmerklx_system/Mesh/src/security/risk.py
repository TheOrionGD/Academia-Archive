"""
Walmerklx — Multi-Signal Enterprise Risk Aggregation Engine.
=============================================================
Consumes real outputs from every mesh security component:
  - Identity & Capability verification
  - OPA / DIFC lattice compliance
  - Provenance taint tracking
  - Behavioral SIEM (Drift & Entropy)
  - Bayesian Trust reputation
  - Enterprise DLP secret scanner
  - Zero-day Prompt Guardrail
  - Circuit Breaker status
  - Shadow Agent discovery

Hard security constraints always override soft risk signals and force DENY.
"""

from typing import Optional, Dict, Any


class RiskModel:
    """
    Aggregates risk signals from all Walmerklx security components into
    an explainable risk evaluation record.
    """

    def evaluate_risk(
        self,
        identity_valid: bool,
        capability_valid: bool,
        opa_allow: bool,
        drift_score: float,
        entropy_score: float,
        trust_score: float,
        provenance_result: Optional[Dict[str, Any]] = None,
        dlp_result: Optional[Dict[str, Any]] = None,
        prompt_guard_result: Optional[Dict[str, Any]] = None,
        circuit_open: bool = False,
        token_exceeded: bool = False,
        is_shadow_agent: bool = False
    ) -> Dict[str, Any]:
        """
        Evaluate risk from all upstream signal sources.
        """
        provenance_result = provenance_result or {}
        dlp_result = dlp_result or {}
        prompt_guard_result = prompt_guard_result or {}

        # ── HARD SECURITY CONSTRAINTS ─────────────────────────────────────────
        # These immediately force CRITICAL or HIGH risk and cannot be overridden.

        if is_shadow_agent:
            return {
                "risk_level": "CRITICAL",
                "score": 100.0,
                "reason": "Rogue Shadow Agent detected — zero ambient authority violation",
                "hard_deny": True,
            }

        if not identity_valid:
            return {
                "risk_level": "CRITICAL",
                "score": 100.0,
                "reason": "Invalid Identity — mTLS/DID verification failed",
                "hard_deny": True,
            }

        if not capability_valid:
            return {
                "risk_level": "CRITICAL",
                "score": 100.0,
                "reason": "Invalid Capability — cryptographic capability verification failed",
                "hard_deny": True,
            }

        if provenance_result.get("is_tainted", False):
            prov_id = provenance_result.get("prov_id", "unknown")
            return {
                "risk_level": "CRITICAL",
                "score": 100.0,
                "reason": f"Tainted Provenance [{prov_id}] — lineage compromised, hard deny",
                "hard_deny": True,
            }

        if dlp_result.get("action") == "BLOCK":
            return {
                "risk_level": "CRITICAL",
                "score": 100.0,
                "reason": dlp_result.get("reason", "DLP Egress policy violation"),
                "hard_deny": True,
            }

        if prompt_guard_result.get("action") == "BLOCK":
            return {
                "risk_level": "CRITICAL",
                "score": 100.0,
                "reason": prompt_guard_result.get("reason", "Prompt injection or jailbreak detected"),
                "hard_deny": True,
            }

        if circuit_open:
            return {
                "risk_level": "HIGH",
                "score": 85.0,
                "reason": "Circuit breaker is OPEN — cascading failure protection active",
                "hard_deny": True,
            }

        if token_exceeded:
            return {
                "risk_level": "HIGH",
                "score": 80.0,
                "reason": "Token or request budget exceeded — Model DoS protection",
                "hard_deny": True,
            }

        if not opa_allow:
            return {
                "risk_level": "HIGH",
                "score": 80.0,
                "reason": "OPA/DIFC Policy Denied — lattice constraint violated",
                "hard_deny": True,
            }

        # ── SOFT RISK SIGNALS ─────────────────────────────────────────────────
        # Additive scoring: combined signals accumulate into an overall score.
        risk_score = 0.0
        reasons: list[str] = []

        if drift_score > 0.8:
            risk_score += 60
            reasons.append(f"Extreme Semantic Drift ({drift_score:.3f})")
        elif drift_score > 0.5:
            risk_score += 40
            reasons.append(f"High Semantic Drift ({drift_score:.3f})")

        if entropy_score > 5.5:
            risk_score += 40
            reasons.append(f"Very High Payload Entropy ({entropy_score:.3f}) — likely obfuscation")
        elif entropy_score > 4.5:
            risk_score += 30
            reasons.append(f"High Payload Entropy ({entropy_score:.3f}) — possible obfuscation")

        if trust_score < 0.15:
            risk_score += 50
            reasons.append(f"Very Low Bayesian Trust ({trust_score:.3f})")
        elif trust_score < 0.3:
            risk_score += 30
            reasons.append(f"Low Bayesian Trust ({trust_score:.3f})")

        # Cap at 100
        risk_score = min(risk_score, 100.0)

        if risk_score >= 70:
            level = "HIGH"
        elif risk_score >= 40:
            level = "MEDIUM"
        else:
            level = "LOW"
            reasons.append("All soft signals within normal range")

        return {
            "risk_level": level,
            "score": risk_score,
            "reason": " | ".join(reasons) if reasons else "Clean",
            "hard_deny": False,
        }
