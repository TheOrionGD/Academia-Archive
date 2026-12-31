"""Clock synchronization and drift verification for audit timestamp integrity."""

from __future__ import annotations

import os
import socket
import struct
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Optional

_NTP_EPOCH_DELTA = 2208988800


@dataclass(frozen=True)
class ClockSyncStatus:
    status: str  # SYNCED | DRIFT_WARNING | DRIFT_CRITICAL | UNVERIFIED
    healthy: bool
    utc_iso: str
    wall_time: float
    monotonic_ns: int
    local_drift_ms: float
    ntp_server: Optional[str]
    ntp_offset_ms: Optional[float]
    last_event_timestamp: Optional[float]
    backward_jump_ms: float
    max_skew_ms: float
    detail: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def query_ntp_offset_ms(server: str, timeout_s: float = 1.5) -> Optional[float]:
    """Query an SNTP/NTP server over UDP/123 and return offset in milliseconds (local - ntp)."""
    packet = b"\x1b" + 47 * b"\0"
    try:
        t1 = time.time()
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(timeout_s)
            sock.sendto(packet, (server, 123))
            data, _ = sock.recvfrom(1024)
        t4 = time.time()
        if len(data) < 48:
            return None
        tx_sec, tx_frac = struct.unpack("!II", data[40:48])
        t3 = (tx_sec - _NTP_EPOCH_DELTA) + (tx_frac / 2**32)
        midpoint = (t1 + t4) / 2.0
        return round((midpoint - t3) * 1000.0, 3)
    except OSError:
        return None


class ClockSyncChecker:
    """Detects wall-clock jumps, backward skew against persisted audit events, and optional NTP drift."""

    def __init__(
        self,
        *,
        max_skew_ms: Optional[float] = None,
        warn_skew_ms: Optional[float] = None,
        ntp_server: Optional[str] = None,
    ) -> None:
        self.max_skew_ms = float(
            max_skew_ms if max_skew_ms is not None else os.getenv("WALMERKLX_AUDIT_MAX_CLOCK_SKEW_MS", "5000")
        )
        self.warn_skew_ms = float(
            warn_skew_ms if warn_skew_ms is not None else os.getenv("WALMERKLX_AUDIT_WARN_CLOCK_SKEW_MS", "1000")
        )
        env_ntp = os.getenv("WALMERKLX_AUDIT_NTP_SERVER", "").strip()
        self.ntp_server = ntp_server if ntp_server is not None else (env_ntp or None)
        self._baseline_wall = time.time()
        self._baseline_mono_ns = time.monotonic_ns()

    def check(self, *, last_event_timestamp: Optional[float] = None) -> ClockSyncStatus:
        wall_now = time.time()
        mono_now_ns = time.monotonic_ns()
        expected_wall = self._baseline_wall + ((mono_now_ns - self._baseline_mono_ns) / 1_000_000_000.0)
        local_drift_ms = round((wall_now - expected_wall) * 1000.0, 3)

        backward_jump_ms = 0.0
        if last_event_timestamp is not None and wall_now < last_event_timestamp:
            backward_jump_ms = round((last_event_timestamp - wall_now) * 1000.0, 3)

        ntp_offset_ms: Optional[float] = None
        if self.ntp_server:
            ntp_offset_ms = query_ntp_offset_ms(self.ntp_server)

        max_observed = max(abs(local_drift_ms), backward_jump_ms, abs(ntp_offset_ms or 0.0))

        if max_observed > self.max_skew_ms:
            status = "DRIFT_CRITICAL"
            healthy = False
            detail = f"Clock drift/skew {max_observed:.1f}ms exceeds critical threshold {self.max_skew_ms:.1f}ms."
        elif max_observed > self.warn_skew_ms:
            status = "DRIFT_WARNING"
            healthy = True
            detail = f"Clock drift/skew {max_observed:.1f}ms exceeds warning threshold {self.warn_skew_ms:.1f}ms."
        elif self.ntp_server and ntp_offset_ms is None:
            status = "UNVERIFIED"
            healthy = True
            detail = f"NTP server '{self.ntp_server}' unreachable; local monotonic clock check passed."
        else:
            status = "SYNCED"
            healthy = True
            detail = "Local monotonic clock check passed" + (
                f" (NTP offset {ntp_offset_ms:.1f}ms)." if ntp_offset_ms is not None else "."
            )

        return ClockSyncStatus(
            status=status,
            healthy=healthy,
            utc_iso=datetime.fromtimestamp(wall_now, tz=timezone.utc).isoformat(),
            wall_time=wall_now,
            monotonic_ns=mono_now_ns,
            local_drift_ms=local_drift_ms,
            ntp_server=self.ntp_server,
            ntp_offset_ms=ntp_offset_ms,
            last_event_timestamp=last_event_timestamp,
            backward_jump_ms=backward_jump_ms,
            max_skew_ms=self.max_skew_ms,
            detail=detail,
        )
