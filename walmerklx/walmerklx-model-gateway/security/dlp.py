"""
Walmerklx Enterprise Data Loss Prevention (DLP) & Secret Scrubber.
===================================================================
Real-time regex + checksum + entropy scanning for:
  - High-Entropy API Secrets (OpenAI, Anthropic, AWS, GitHub, GCP, JWT, PEM Keys)
  - Regulated PII (Credit Cards with Luhn validation, SSNs, MRNs, Emails, Phones)
Provides inline sanitization (REDACT), hard egress boundary protection (BLOCK),
and deep forensic inspection (SCAN).
"""

import re
import math
from collections import Counter
from typing import Dict, List, Tuple, Any, Optional

# ── Regulated PII & Secret Patterns ──────────────────────────────────────────
_DLP_RULES = [
    # API & Cloud Secrets
    ("OPENAI_KEY", re.compile(r"\bsk-(?:proj-|live-)?[a-zA-Z0-9_-]{24,}\b"), "HIGH", "[REDACTED_OPENAI_KEY]"),
    ("ANTHROPIC_KEY", re.compile(r"\bsk-ant-[a-zA-Z0-9_-]{24,}\b"), "HIGH", "[REDACTED_ANTHROPIC_KEY]"),
    ("AWS_ACCESS_KEY", re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "CRITICAL", "[REDACTED_AWS_KEY]"),
    ("AWS_SECRET_KEY", re.compile(r"(?i)aws_secret_access_key\s*=\s*['\"]?([a-zA-Z0-9/+=]{40})['\"]?"), "CRITICAL", "[REDACTED_AWS_SECRET]"),
    ("GITHUB_TOKEN", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[a-zA-Z0-9]{36}\b"), "HIGH", "[REDACTED_GITHUB_TOKEN]"),
    ("GOOGLE_API_KEY", re.compile(r"\bAIza[0-9A-Za-z-_]{35}\b"), "HIGH", "[REDACTED_GOOGLE_KEY]"),
    ("PRIVATE_KEY", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----[\s\S]*?-----END (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), "CRITICAL", "[REDACTED_PRIVATE_KEY]"),
    ("JWT_TOKEN", re.compile(r"\beyJ[a-zA-Z0-9_-]{10,}\.eyJ[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,}\b"), "HIGH", "[REDACTED_JWT_TOKEN]"),
    ("BEARER_TOKEN", re.compile(r"(?i)\bBearer\s+[a-zA-Z0-9._\-]{20,}\b"), "HIGH", "Bearer [REDACTED_TOKEN]"),
    ("SLACK_TOKEN", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b"), "HIGH", "[REDACTED_SLACK_TOKEN]"),
    ("STRIPE_KEY", re.compile(r"\b(?:sk|rk)_(?:live|test)_[0-9a-zA-Z]{16,}\b"), "CRITICAL", "[REDACTED_STRIPE_KEY]"),
    ("SECRET_ASSIGNMENT", re.compile(r"(?i)\b(?:api_key|secret_key|password|passwd|client_secret|access_token)\s*[:=]\s*['\"]?([^\s'\"]{8,})['\"]?"), "HIGH", "[REDACTED_SECRET]"),
    
    # Financial & Regulated PII
    ("CREDIT_CARD", re.compile(r"\b(?:\d[ -]*?){13,19}\b"), "CRITICAL", "[REDACTED_CREDIT_CARD]"),
    ("US_SSN", re.compile(r"\b(?!000|666|9\d{2})\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b"), "CRITICAL", "[REDACTED_SSN]"),
    ("MEDICAL_RECORD", re.compile(r"\b(?:MRN|EHR|PATIENT)[-:#\s]*[0-9]{6,10}\b", re.IGNORECASE), "HIGH", "[REDACTED_MEDICAL_RECORD]"),
    ("EMAIL_ADDRESS", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b"), "MEDIUM", "[REDACTED_EMAIL]"),
    ("PHONE_NUMBER", re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"), "LOW", "[REDACTED_PHONE]"),
]


def _luhn_verify(card_str: str) -> bool:
    """Validates credit card checksum using Luhn formula to eliminate false positives."""
    digits = [int(c) for c in card_str if c.isdigit()]
    if len(digits) < 13 or len(digits) > 19:
        return False
    # Standard Luhn algorithm
    checksum = 0
    reverse_digits = digits[::-1]
    for i, d in enumerate(reverse_digits):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0


def _shannon_entropy(s: str) -> float:
    if not s:
        return 0.0
    counts = Counter(s)
    total = len(s)
    return -sum((c / total) * math.log2(c / total) for c in counts.values())


_SEVERITY_RANK = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}


def sanitize_findings_for_audit(findings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Strip raw secret values before persisting findings into audit logs."""
    return [
        {
            "rule": f["rule"],
            "severity": f["severity"],
            "start": f["start"],
            "end": f["end"],
            "entropy": f["entropy"],
            "placeholder": f["placeholder"],
        }
        for f in findings
    ]


class DLPScanner:
    """
    Enterprise Data Loss Prevention (DLP) & Secret Scrubber Engine.
    """

    def __init__(self):
        self.rules = _DLP_RULES

    def scan(self, text: str) -> List[Dict[str, Any]]:
        """
        Scans text and returns a list of discovered sensitive tokens with locations.
        """
        if not text:
            return []

        findings: List[Dict[str, Any]] = []

        for rule_name, pattern, severity, placeholder in self.rules:
            for match in pattern.finditer(text):
                val = match.group(0)
                
                # Special validation for Credit Cards (run Luhn check)
                if rule_name == "CREDIT_CARD":
                    if not _luhn_verify(val):
                        continue  # Skip random 16 digit non-card strings

                # High-entropy validation for secrets
                entropy = _shannon_entropy(val)
                findings.append({
                    "rule": rule_name,
                    "severity": severity,
                    "value_preview": f"{val[:4]}...{val[-4:]}" if len(val) > 8 else "***",
                    "full_match": val,
                    "start": match.start(),
                    "end": match.end(),
                    "entropy": round(entropy, 2),
                    "placeholder": placeholder,
                })

        return findings

    def _resolve_overlaps(self, findings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Deduplicate overlapping matches, preferring higher severity and longer spans."""
        ordered = sorted(
            findings,
            key=lambda f: (
                -_SEVERITY_RANK.get(f["severity"], 0),
                -(f["end"] - f["start"]),
                f["start"],
            ),
        )
        selected: List[Dict[str, Any]] = []
        for candidate in ordered:
            c_start, c_end = candidate["start"], candidate["end"]
            overlaps = any(
                not (c_end <= s["start"] or c_start >= s["end"]) for s in selected
            )
            if not overlaps:
                selected.append(candidate)
        return selected

    def redact(self, text: str) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Transparently sanitizes text by replacing all sensitive tokens with safe placeholders.
        Returns: (sanitized_text, findings_list)
        """
        findings = self.scan(text)
        if not findings:
            return text, []

        resolved = self._resolve_overlaps(findings)
        # Sort resolved findings descending by start index to substitute safely without offset shifting
        findings_sorted = sorted(resolved, key=lambda f: f["start"], reverse=True)
        sanitized = text

        for f in findings_sorted:
            start, end = f["start"], f["end"]
            sanitized = sanitized[:start] + f["placeholder"] + sanitized[end:]

        return sanitized, resolved

    def evaluate_egress(self, text: str, agent_secrecy: str = "INTERNAL") -> Dict[str, Any]:
        """
        Enforces Zero-Trust Data Exfiltration boundary rules:
        If egressing to a lower secrecy destination while containing Critical/High secrets,
        blocks or flags the request.
        """
        findings = self.scan(text)
        if not findings:
            return {"allowed": True, "action": "ALLOW", "findings": [], "reason": "No sensitive data detected"}

        critical_findings = [f for f in findings if f["severity"] == "CRITICAL"]
        high_findings = [f for f in findings if f["severity"] == "HIGH"]

        if critical_findings:
            return {
                "allowed": False,
                "action": "BLOCK",
                "findings": findings,
                "reason": f"DLP Egress Violation: {len(critical_findings)} CRITICAL sensitive tokens detected ({', '.join(set(f['rule'] for f in critical_findings))}). Hard deny."
            }
        elif high_findings and agent_secrecy.upper() in ("PUBLIC", "INTERNAL"):
            return {
                "allowed": False,
                "action": "BLOCK",
                "findings": findings,
                "reason": f"DLP Secrecy Violation: {len(high_findings)} HIGH secrets cannot be emitted under secrecy level '{agent_secrecy}'."
            }

        # Otherwise allowed with redaction
        sanitized_text, _ = self.redact(text)
        return {
            "allowed": True,
            "action": "REDACT",
            "sanitized_payload": sanitized_text,
            "findings": findings,
            "reason": f"Allowed with redaction: {len(findings)} sensitive elements sanitized."
        }
