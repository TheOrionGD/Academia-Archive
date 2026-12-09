"""
Walmerklx Token-Bucket Rate Limiter & Cost Budgeting Engine.
=============================================================
Enforces multi-dimensional rate limiting:
  1. Requests Per Minute (RPM)
  2. Tokens Per Minute (TPM - prompt + completion)
  3. Hourly USD Spend Budget ($)
  4. Runaway Cost Anomaly Detection (spikes > 300% flagged as Model DoS)
"""

import time
import threading
import logging
from typing import Dict, Optional, Tuple

logger = logging.getLogger(__name__)


class TokenLimitExceeded(Exception):
    """Raised when an agent exceeds its token or request rate limit."""
    def __init__(self, message: str, retry_after_seconds: float, limit_type: str):
        super().__init__(message)
        self.retry_after_seconds = retry_after_seconds
        self.limit_type = limit_type


class RunawayCostError(Exception):
    """Raised when an agent exhibits a catastrophic runaway token surge (>300%)."""
    def __init__(self, message: str, surge_factor: float):
        super().__init__(message)
        self.surge_factor = surge_factor


class AgentBucket:
    """Token-bucket state for an individual agent."""
    def __init__(
        self,
        max_rpm: int = 120,
        max_tpm: int = 100_000,
        hourly_budget_usd: float = 25.0,
        cost_per_1k_tokens: float = 0.002
    ):
        self.max_rpm = max_rpm
        self.max_tpm = max_tpm
        self.hourly_budget_usd = hourly_budget_usd
        self.cost_per_1k_tokens = cost_per_1k_tokens

        self.req_tokens = float(max_rpm)
        self.llm_tokens = float(max_tpm)
        self.last_refill = time.time()
        
        # Hourly budget tracking
        self.hour_window_start = time.time()
        self.hourly_tokens_spent = 0
        self.hourly_usd_spent = 0.0

        # Anomaly / Surge tracking
        self.history_windows: list[Tuple[float, int]] = []  # (timestamp, token_count)

    def refill(self, now: float):
        elapsed = now - self.last_refill
        if elapsed > 0:
            # Refill requests (per minute)
            self.req_tokens = min(float(self.max_rpm), self.req_tokens + elapsed * (self.max_rpm / 60.0))
            # Refill tokens (per minute)
            self.llm_tokens = min(float(self.max_tpm), self.llm_tokens + elapsed * (self.max_tpm / 60.0))
            self.last_refill = now

        # Reset hourly window if 3600s passed
        if now - self.hour_window_start >= 3600.0:
            self.hour_window_start = now
            self.hourly_tokens_spent = 0
            self.hourly_usd_spent = 0.0

        # Prune history windows older than 5 minutes
        cutoff = now - 300.0
        self.history_windows = [(ts, cnt) for ts, cnt in self.history_windows if ts >= cutoff]


class TokenBucketLimiter:
    """
    Enterprise Gateway Token-Bucket Rate Limiter & Budget Defense Engine.
    Protects multi-agent meshes against Model DoS, runaway loops, and budget exhaustion.
    """

    def __init__(
        self,
        default_max_rpm: int = 120,
        default_max_tpm: int = 100_000,
        default_hourly_budget_usd: float = 50.0,
        default_cost_per_1k: float = 0.002
    ):
        self.default_max_rpm = default_max_rpm
        self.default_max_tpm = default_max_tpm
        self.default_hourly_budget_usd = default_hourly_budget_usd
        self.default_cost_per_1k = default_cost_per_1k

        self._buckets: Dict[str, AgentBucket] = {}
        self._lock = threading.Lock()

    def _get_or_create_bucket(self, agent_id: str) -> AgentBucket:
        if agent_id not in self._buckets:
            self._buckets[agent_id] = AgentBucket(
                max_rpm=self.default_max_rpm,
                max_tpm=self.default_max_tpm,
                hourly_budget_usd=self.default_hourly_budget_usd,
                cost_per_1k_tokens=self.default_cost_per_1k
            )
        return self._buckets[agent_id]

    def set_agent_limits(
        self,
        agent_id: str,
        max_rpm: Optional[int] = None,
        max_tpm: Optional[int] = None,
        hourly_budget_usd: Optional[float] = None
    ):
        """Configure custom limits for a specific high-value or restricted agent."""
        with self._lock:
            bucket = self._get_or_create_bucket(agent_id)
            if max_rpm is not None:
                diff_rpm = max_rpm - bucket.max_rpm
                bucket.max_rpm = max_rpm
                bucket.req_tokens = min(float(max_rpm), max(0.0, bucket.req_tokens + diff_rpm))
            if max_tpm is not None:
                diff_tpm = max_tpm - bucket.max_tpm
                bucket.max_tpm = max_tpm
                bucket.llm_tokens = min(float(max_tpm), max(0.0, bucket.llm_tokens + diff_tpm))
            if hourly_budget_usd is not None:
                bucket.hourly_budget_usd = hourly_budget_usd

    def estimate_tokens(self, payload: str) -> int:
        """Heuristic token estimation: ~4 chars per token, minimum 1."""
        if not payload:
            return 1
        return max(1, len(payload) // 4)

    def consume(
        self,
        agent_id: str,
        estimated_tokens: int = 100,
        auto_estimate_payload: Optional[str] = None
    ) -> dict:
        """
        Attempts to consume 1 request and `estimated_tokens` from the agent's bucket.
        Raises TokenLimitExceeded or RunawayCostError on violation.
        """
        if auto_estimate_payload is not None:
            estimated_tokens = self.estimate_tokens(auto_estimate_payload)

        now = time.time()
        with self._lock:
            bucket = self._get_or_create_bucket(agent_id)
            bucket.refill(now)

            # 1. Check Request Rate (RPM)
            if bucket.req_tokens < 1.0:
                retry_after = (1.0 - bucket.req_tokens) / (bucket.max_rpm / 60.0)
                raise TokenLimitExceeded(
                    f"Agent '{agent_id}' exceeded requests/minute limit ({bucket.max_rpm} RPM).",
                    retry_after_seconds=round(max(0.1, retry_after), 2),
                    limit_type="RPM"
                )

            # 2. Check Token Rate (TPM)
            if bucket.llm_tokens < float(estimated_tokens):
                needed = float(estimated_tokens) - bucket.llm_tokens
                retry_after = needed / (bucket.max_tpm / 60.0)
                raise TokenLimitExceeded(
                    f"Agent '{agent_id}' exceeded tokens/minute limit ({bucket.max_tpm} TPM). Needed {estimated_tokens}.",
                    retry_after_seconds=round(max(0.1, retry_after), 2),
                    limit_type="TPM"
                )

            # 3. Check Hourly USD Budget
            projected_cost = (estimated_tokens / 1000.0) * bucket.cost_per_1k_tokens
            if bucket.hourly_usd_spent + projected_cost > bucket.hourly_budget_usd:
                raise TokenLimitExceeded(
                    f"Agent '{agent_id}' exhausted hourly spend budget (${bucket.hourly_budget_usd:.2f}). Current spent: ${bucket.hourly_usd_spent:.2f}.",
                    retry_after_seconds=round(max(1.0, 3600.0 - (now - bucket.hour_window_start)), 2),
                    limit_type="HOURLY_BUDGET"
                )

            # 4. Runaway Surge / Anomaly Detection
            # Calculate tokens in last 30 seconds vs previous 60 seconds
            recent_30s = sum(cnt for ts, cnt in bucket.history_windows if ts >= now - 30.0)
            prior_60s = sum(cnt for ts, cnt in bucket.history_windows if now - 90.0 <= ts < now - 30.0)
            if prior_60s >= 1000 and (recent_30s * 2) > (prior_60s * 3.5):
                surge_factor = (recent_30s * 2) / prior_60s
                logger.critical(
                    f"[RunawayCost] Agent '{agent_id}' triggered runaway token surge ({surge_factor:.2f}x spike). Flagging Model DoS."
                )
                raise RunawayCostError(
                    f"Runaway token surge detected ({surge_factor:.2f}x sudden acceleration). Model DoS prevention triggered.",
                    surge_factor=round(surge_factor, 2)
                )

            # Commit consumption
            bucket.req_tokens -= 1.0
            bucket.llm_tokens -= float(estimated_tokens)
            bucket.hourly_tokens_spent += estimated_tokens
            bucket.hourly_usd_spent += projected_cost
            bucket.history_windows.append((now, estimated_tokens))

            return {
                "allowed": True,
                "agent_id": agent_id,
                "consumed_tokens": estimated_tokens,
                "remaining_rpm": int(bucket.req_tokens),
                "remaining_tpm": int(bucket.llm_tokens),
                "hourly_usd_spent": round(bucket.hourly_usd_spent, 4),
                "hourly_budget_usd": bucket.hourly_budget_usd,
                "reset_in_seconds": round(max(0.0, 3600.0 - (now - bucket.hour_window_start)), 1),
            }

    def get_metrics(self, agent_id: str) -> dict:
        """Returns live token consumption metrics for an agent."""
        now = time.time()
        with self._lock:
            bucket = self._get_or_create_bucket(agent_id)
            bucket.refill(now)
            return {
                "agent_id": agent_id,
                "remaining_requests": int(bucket.req_tokens),
                "max_rpm": bucket.max_rpm,
                "remaining_tokens": int(bucket.llm_tokens),
                "max_tpm": bucket.max_tpm,
                "hourly_tokens_spent": bucket.hourly_tokens_spent,
                "hourly_usd_spent": round(bucket.hourly_usd_spent, 4),
                "hourly_budget_usd": bucket.hourly_budget_usd,
                "budget_utilization_pct": round((bucket.hourly_usd_spent / max(0.01, bucket.hourly_budget_usd)) * 100.0, 2),
            }

    def reset(self, agent_id: str):
        with self._lock:
            if agent_id in self._buckets:
                del self._buckets[agent_id]
