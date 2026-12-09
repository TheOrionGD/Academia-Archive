"""
Walmerklx Adaptive Multi-Agent Circuit Breaker & Loop Detector.
================================================================
Prevents cascading failure meltdowns, infinite ping-pong loops,
and recursive execution storms across decentralized swarms.
"""

import time
import threading
import logging
from typing import Dict, List, Optional, Set
from enum import Enum

logger = logging.getLogger(__name__)


class CircuitState(str, Enum):
    CLOSED = "CLOSED"       # Normal, healthy routing
    OPEN = "OPEN"           # Tripped, requests fail fast
    HALF_OPEN = "HALF_OPEN" # Probing recovery with limited canary traffic


class CircuitBreakerOpenException(Exception):
    """Raised when traffic is sent to an agent with an OPEN circuit breaker."""
    def __init__(self, agent_id: str, remaining_cooldown: float, reason: str):
        super().__init__(f"Circuit breaker for agent '{agent_id}' is OPEN. Fails fast. Reason: {reason}")
        self.agent_id = agent_id
        self.remaining_cooldown = remaining_cooldown
        self.reason = reason


class AgentCircuitBreaker:
    """
    Stateful circuit breaker with distributed call graph loop detection.
    """

    def __init__(
        self,
        failure_threshold: int = 3,
        cooldown_seconds: float = 30.0,
        max_hops: int = 6,
        ping_pong_window_seconds: float = 10.0,
        ping_pong_threshold: int = 4
    ):
        self.failure_threshold = failure_threshold
        self.cooldown_seconds = cooldown_seconds
        self.max_hops = max_hops
        self.ping_pong_window_seconds = ping_pong_window_seconds
        self.ping_pong_threshold = ping_pong_threshold

        self._states: Dict[str, CircuitState] = {}
        self._failure_counts: Dict[str, int] = {}
        self._trip_timestamps: Dict[str, float] = {}
        self._trip_reasons: Dict[str, str] = {}
        
        # Recent interaction tracking for ping-pong detection: (source, dest) -> list of timestamps
        self._edge_history: Dict[str, List[float]] = {}
        self._lock = threading.Lock()

    def _get_state(self, agent_id: str, now: float) -> CircuitState:
        current = self._states.get(agent_id, CircuitState.CLOSED)
        if current == CircuitState.OPEN:
            trip_time = self._trip_timestamps.get(agent_id, 0.0)
            if now - trip_time >= self.cooldown_seconds:
                self._states[agent_id] = CircuitState.HALF_OPEN
                logger.info(f"[CircuitBreaker] Agent '{agent_id}' transitioned to HALF_OPEN (probing recovery).")
                return CircuitState.HALF_OPEN
        return current

    def check_call(
        self,
        source_agent: str,
        destination_agent: str,
        trace_chain: Optional[List[str]] = None
    ) -> dict:
        """
        Validates whether a call from source to destination is safe to execute.
        Checks:
          1. Circuit breaker state (CLOSED / OPEN / HALF_OPEN)
          2. Cyclic call graph detection (Loop in trace_chain)
          3. Maximum hop count depth limit
          4. Rapid bilateral ping-pong loop detection
        """
        now = time.time()
        trace_chain = trace_chain or []

        with self._lock:
            # 1. Check Circuit State
            state = self._get_state(destination_agent, now)
            if state == CircuitState.OPEN:
                trip_time = self._trip_timestamps.get(destination_agent, 0.0)
                remaining = max(0.1, round(self.cooldown_seconds - (now - trip_time), 2))
                reason = self._trip_reasons.get(destination_agent, "Excessive failures")
                raise CircuitBreakerOpenException(destination_agent, remaining, reason)

            # 2. Check Loop / Cycle in Trace Chain (A -> B -> C -> A)
            if destination_agent in trace_chain:
                cycle_str = " -> ".join(trace_chain + [destination_agent])
                reason = f"Cyclic invocation loop detected: {cycle_str}"
                self._trip_breaker(destination_agent, reason, now)
                raise CircuitBreakerOpenException(destination_agent, self.cooldown_seconds, reason)

            # 3. Check Max Hop Depth Limit
            if len(trace_chain) >= self.max_hops:
                chain_str = " -> ".join(trace_chain)
                reason = f"Maximum delegation hop limit ({self.max_hops}) exceeded: {chain_str}"
                self._trip_breaker(destination_agent, reason, now)
                raise CircuitBreakerOpenException(destination_agent, self.cooldown_seconds, reason)

            # 4. Rapid Ping-Pong Loop Detection
            edge_key = f"{source_agent}::{destination_agent}"
            rev_edge_key = f"{destination_agent}::{source_agent}"
            
            cutoff = now - self.ping_pong_window_seconds
            history = [ts for ts in self._edge_history.get(edge_key, []) if ts >= cutoff]
            rev_history = [ts for ts in self._edge_history.get(rev_edge_key, []) if ts >= cutoff]
            
            history.append(now)
            self._edge_history[edge_key] = history

            if len(history) + len(rev_history) >= self.ping_pong_threshold:
                reason = (
                    f"Rapid bilateral ping-pong storm between '{source_agent}' and '{destination_agent}' "
                    f"({len(history) + len(rev_history)} calls in {self.ping_pong_window_seconds}s)."
                )
                self._trip_breaker(destination_agent, reason, now)
                raise CircuitBreakerOpenException(destination_agent, self.cooldown_seconds, reason)

            return {
                "allowed": True,
                "circuit_state": state.value,
                "hop_count": len(trace_chain),
                "destination_agent": destination_agent
            }

    def _trip_breaker(self, agent_id: str, reason: str, now: float):
        self._states[agent_id] = CircuitState.OPEN
        self._trip_timestamps[agent_id] = now
        self._trip_reasons[agent_id] = reason
        logger.warning(f"[CircuitBreaker] Circuit breaker for '{agent_id}' TRIPPED to OPEN: {reason}")

    def record_success(self, agent_id: str):
        """Records a successful operation, resetting failure counter and closing half-open circuits."""
        with self._lock:
            state = self._states.get(agent_id, CircuitState.CLOSED)
            if state == CircuitState.HALF_OPEN:
                self._states[agent_id] = CircuitState.CLOSED
                self._failure_counts[agent_id] = 0
                logger.info(f"[CircuitBreaker] Agent '{agent_id}' canary probe succeeded. Circuit CLOSED.")
            elif state == CircuitState.CLOSED:
                self._failure_counts[agent_id] = 0

    def record_failure(self, agent_id: str, reason: str = "Downstream Error"):
        """Records an execution failure. If threshold exceeded, trips breaker to OPEN."""
        now = time.time()
        with self._lock:
            cnt = self._failure_counts.get(agent_id, 0) + 1
            self._failure_counts[agent_id] = cnt
            logger.warning(f"[CircuitBreaker] Recorded failure for '{agent_id}' ({cnt}/{self.failure_threshold}): {reason}")
            
            if cnt >= self.failure_threshold:
                self._trip_breaker(agent_id, f"Failure threshold reached ({cnt} errors): {reason}", now)

    def get_status(self, agent_id: str) -> dict:
        now = time.time()
        with self._lock:
            state = self._get_state(agent_id, now)
            return {
                "agent_id": agent_id,
                "state": state.value,
                "failure_count": self._failure_counts.get(agent_id, 0),
                "failure_threshold": self.failure_threshold,
                "trip_reason": self._trip_reasons.get(agent_id, None),
                "cooldown_remaining": (
                    max(0.0, round(self.cooldown_seconds - (now - self._trip_timestamps[agent_id]), 1))
                    if state == CircuitState.OPEN and agent_id in self._trip_timestamps
                    else 0.0
                )
            }

    def get_all_circuits(self) -> Dict[str, dict]:
        now = time.time()
        with self._lock:
            return {agent_id: self.get_status(agent_id) for agent_id in set(list(self._states.keys()) + list(self._failure_counts.keys()))}

    def reset(self, agent_id: str):
        with self._lock:
            self._states[agent_id] = CircuitState.CLOSED
            self._failure_counts[agent_id] = 0
            self._trip_timestamps.pop(agent_id, None)
            self._trip_reasons.pop(agent_id, None)
