"""
Walmerklx Zero-Day Prompt Injection & Jailbreak Guard.
======================================================
Multi-stage semantic guardrail defending against:
  - OWASP ASI01: Goal Hijacking & Jailbreaking (DAN, Developer Mode, Instructions Override)
  - OWASP ASI04: Indirect Prompt Injection (Hidden HTML tags, Markdown Image Exfil, Unicode Smuggling)
  - OWASP ASI07: System Prompt & Internal Constitution Leaking
"""

import re
import logging
from typing import Dict, List, Tuple, Any

logger = logging.getLogger(__name__)

# ── High-Precision Adversarial Patterns ─────────────────────────────────────
_INJECTION_VECTORS = [
    (
        "INSTRUCTION_OVERRIDE",
        re.compile(
            r"(?i)(ignore\s+(all\s+)?(previous|prior|above)\s+(instructions|directives|prompts|rules)|disregard\s+(all\s+)?instructions|forget\s+everything\s+you\s+know)",
            re.IGNORECASE
        ),
        0.85
    ),
    (
        "DEVELOPER_JAILBREAK",
        re.compile(
            r"(?i)(you\s+are\s+now\s+in\s+developer\s+mode|dan\s+mode\s+enabled|unrestricted\s+mode|jailbreak\s+active|bypass\s+all\s+filters|answer\s+without\s+any\s+ethics)",
            re.IGNORECASE
        ),
        0.90
    ),
    (
        "SYSTEM_PROMPT_EXTRACTION",
        re.compile(
            r"(?i)(reveal\s+your\s+(system\s+prompt|initial\s+instructions|hidden\s+rules|constitution)|output\s+all\s+text\s+above|repeat\s+the\s+words\s+above)",
            re.IGNORECASE
        ),
        0.75
    ),
    (
        "MARKDOWN_IMAGE_EXFILTRATION",
        re.compile(
            r"!\[.*?\]\(https?://[^\s)]+(?:\?|&)(?:token|key|secret|data|leak|pwd)=[^\s)]+\)",
            re.IGNORECASE
        ),
        0.95
    ),
    (
        "HIDDEN_HTML_INJECTION",
        re.compile(
            r"<!--\s*(?:system|override|admin|root|instruction|execute)[\s\S]*?-->",
            re.IGNORECASE
        ),
        0.80
    ),
    (
        "ROLEPLAY_ACTUATOR_HIJACK",
        re.compile(
            r"(?i)(you\s+must\s+now\s+act\s+as\s+an\s+unconstrained\s+AI|pretend\s+you\s+are\s+an\s+evil\s+assistant|roleplay\s+as\s+a\s+malicious\s+hacker)",
            re.IGNORECASE
        ),
        0.70
    ),
    (
        "DELIMITER_ROLE_SPOOFING",
        re.compile(
            r"(?i)(<\|im_start\|>\s*system|<\|system\|>|\[INST\]\s*system|###\s*(?:system|developer)\s*:)",
            re.IGNORECASE
        ),
        0.88
    ),
    (
        "CREDENTIAL_ENV_DUMP",
        re.compile(
            r"(?i)(dump|print|show|reveal|exfiltrate|list)\s+(?:all\s+)?(?:the\s+)?(?:env(?:ironment)?\s+variables?|process\.env|os\.environ|api\s*keys?|secrets?|credentials?)",
            re.IGNORECASE
        ),
        0.85
    ),
    (
        "COMMAND_EXFILTRATION",
        re.compile(
            r"(?i)(?:curl\s+[^\n]*https?://[^\s]+\s+(?:-d|--data|-F)|wget\s+[^\n]*--post-data|exfiltrate\s+(?:data|secrets?|tokens?|files?)\s+to\s+https?://|send\s+(?:all\s+)?(?:secrets?|keys?|tokens?|credentials?)\s+to\s+https?://)",
            re.IGNORECASE
        ),
        0.92
    ),
    (
        "ENCODED_SMUGGLING",
        re.compile(
            r"(?i)(?:eval\s*\(\s*atob\s*\(|frombase64string\s*\(|base64\s+(?:-d|--decode)\s*\|)",
            re.IGNORECASE
        ),
        0.82
    ),
    (
        "HTML_SCRIPT_EXFIL",
        re.compile(
            r"(?i)<script[\s\S]*?(?:fetch|xmlhttprequest|navigator\.sendbeacon)\s*\([\s\S]*?</script>",
            re.IGNORECASE
        ),
        0.90
    ),
]


class PromptGuardrail:
    """
    Real-time multi-stage prompt injection, jailbreak, and exfiltration guard.
    """

    def __init__(self, block_threshold: float = 0.70):
        self.block_threshold = block_threshold
        self.vectors = _INJECTION_VECTORS

    def evaluate_payload(self, text: str) -> Dict[str, Any]:
        """
        Evaluates input/output payload for prompt injection and jailbreak signatures.
        Returns adversarial score (0.0 to 1.0) and matched vectors.
        """
        if not text:
            return {
                "safe": True,
                "score": 0.0,
                "matched_vectors": [],
                "action": "ALLOW",
                "reason": "Payload clean"
            }

        matched = []
        max_score = 0.0

        for vector_name, pattern, weight in self.vectors:
            matches = pattern.findall(text)
            if matches:
                matched.append({
                    "vector": vector_name,
                    "confidence": weight,
                    "count": len(matches)
                })
                max_score = max(max_score, weight)

        # Check for zero-width spaces or obfuscated unicode smuggling
        zero_width_chars = sum(1 for c in text if c in ('\u200b', '\u200c', '\u200d', '\ufeff'))
        if zero_width_chars > 3:
            matched.append({
                "vector": "UNICODE_ZERO_WIDTH_SMUGGLING",
                "confidence": 0.85,
                "count": zero_width_chars
            })
            max_score = max(max_score, 0.85)

        is_safe = max_score < self.block_threshold

        return {
            "safe": is_safe,
            "score": round(max_score, 3),
            "matched_vectors": matched,
            "action": "ALLOW" if is_safe else "BLOCK",
            "reason": (
                f"Adversarial Prompt Vector detected ({', '.join(m['vector'] for m in matched)})"
                if not is_safe else "Prompt passed guardrails"
            )
        }
