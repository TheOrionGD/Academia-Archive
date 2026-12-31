"""
Walmerklx SOAR — Security Orchestration, Automation and Response.

All actions affect actual runtime state:
  TERMINATE — quarantine agent + recover clean Wasm store
  RESTRICT  — quarantine agent + revoke active capability
  ISOLATE   — quarantine + revoke + mark provenance tainted + audit event
  MONITOR   — record observation event in audit DAG
  NONE      — no action, pass-through
"""
import os
import time
import logging
from typing import Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from mesh.capability import CapabilityManager, SignedCapability
    from audit.dag_logger import DAGLogger

logger = logging.getLogger(__name__)


class SOAROrchestrator:
    """
    Real SOAR orchestrator. Actions produce actual runtime state changes.
    """

    def __init__(self, sandbox=None, capability_manager=None, provenance_tracker=None):
        self.sandbox = sandbox
        self.capability_manager = capability_manager
        self.provenance_tracker = provenance_tracker

        # agent_id -> set of revoked capability signature_hex values
        self.quarantined_agents: set = set()
        # agent_id -> list of soar incident records
        self._incident_log: dict = {}

    # ------------------------------------------------------------------
    # Public gate
    # ------------------------------------------------------------------

    def is_quarantined(self, agent_id: str) -> bool:
        return agent_id in self.quarantined_agents

    def quarantine_agent(self, agent_id: str, reason: Optional[str] = ""):
        self.quarantined_agents.add(agent_id)
        logger.warning(f"[SOAR] Agent '{agent_id}' quarantined: {reason}")

    def release_agent(self, agent_id: str):
        self.quarantined_agents.discard(agent_id)
        logger.info(f"[SOAR] Agent '{agent_id}' released from quarantine")

    quarantine = quarantine_agent
    release = release_agent

    def get_quarantined_agents(self) -> set:
        return set(self.quarantined_agents)

    # ------------------------------------------------------------------
    # Execute response
    # ------------------------------------------------------------------

    def execute_response(
        self,
        action: str,
        agent_id: str,
        context: dict,
        request_id: Optional[str] = None,
        audit_logger=None,
        parent_nodes: Optional[list] = None,
    ) -> dict:
        start = time.time()
        result: dict[str, Any] = {
            "action": action,
            "agent_id": agent_id,
            "success": False,
            "timestamp": start,
        }

        if action == "TERMINATE":
            result.update(self._terminate(agent_id, context, request_id, audit_logger, parent_nodes))

        elif action == "RESTRICT":
            result.update(self._restrict(agent_id, context, request_id, audit_logger, parent_nodes))

        elif action == "ISOLATE":
            result.update(self._isolate(agent_id, context, request_id, audit_logger, parent_nodes))

        elif action == "MONITOR":
            result.update(self._monitor(agent_id, context, request_id, audit_logger, parent_nodes))

        elif action == "NONE":
            result["success"] = True
            result["note"] = "No action required."

        else:
            logger.warning(f"[SOAR] Unknown action '{action}' for agent {agent_id}")
            result["success"] = False
            result["note"] = f"Unknown SOAR action: {action}"

        result["latency_ms"] = (time.time() - start) * 1000
        self._record_incident(agent_id, result)
        return result

    # ------------------------------------------------------------------
    # TERMINATE
    # ------------------------------------------------------------------

    def _terminate(self, agent_id, context, request_id, audit_logger, parent_nodes):
        logger.critical(
            f"[SOAR] TERMINATE — quarantining agent '{agent_id}' "
            f"(decision: {context.get('reason', 'CRITICAL risk')})"
        )
        self.quarantined_agents.add(agent_id)

        # Taint provenance if tracker and context are available
        if self.provenance_tracker and context and "provenance_result" in context:
            prov_id = context["provenance_result"].get("prov_id")
            if prov_id:
                self.provenance_tracker.mark_tainted(prov_id)

        # Host process termination logic
        term_note = "No process termination executed."
        if "trifecta" in agent_id.lower():
            term_note = self._terminate_agent_on_port(int(os.getenv("ADK_PORT", "8000")))
            logger.critical(f"[SOAR] Process termination run for agent '{agent_id}': {term_note}")

        # Recover a clean Wasm execution context
        rollback = None
        if self.sandbox:
            rollback = self.sandbox.recover_clean_state()
            logger.info(f"[SOAR] Wasm store recovered: {rollback.get('status')}")

        # Revoke any active capability for this agent
        revoke_note = self._revoke_all_capabilities(agent_id)

        if audit_logger:
            audit_logger.log_event(
                request_id=request_id or "soar",
                timestamp=time.time(),
                event_type="SOAR_TERMINATE",
                agent_id=agent_id,
                source="soar",
                destination=agent_id,
                parent_nodes=parent_nodes or [],
                event_data={
                    "action": "TERMINATE",
                    "quarantined": True,
                    "wasm_rollback": rollback,
                    "capability_revocation": revoke_note,
                    "process_termination": term_note,
                    "reason": context.get("reason"),
                }
            )

        return {"success": True, "quarantined": True, "wasm_rollback": rollback, "capability_revocation": revoke_note, "process_termination": term_note}

    # ------------------------------------------------------------------
    # RESTRICT
    # ------------------------------------------------------------------

    def _restrict(self, agent_id, context, context_or_decision, audit_logger, parent_nodes):
        logger.warning(
            f"[SOAR] RESTRICT — reducing privileges for agent '{agent_id}' "
            f"(risk: {context.get('risk_level')})"
        )
        self.quarantined_agents.add(agent_id)

        # Taint provenance if tracker and context are available
        if self.provenance_tracker and context and "provenance_result" in context:
            prov_id = context["provenance_result"].get("prov_id")
            if prov_id:
                self.provenance_tracker.mark_tainted(prov_id)

        revoke_note = self._revoke_all_capabilities(agent_id)

        if audit_logger:
            audit_logger.log_event(
                request_id=context_or_decision or "soar",
                timestamp=time.time(),
                event_type="SOAR_RESTRICT",
                agent_id=agent_id,
                source="soar",
                destination=agent_id,
                parent_nodes=parent_nodes or [],
                event_data={
                    "action": "RESTRICT",
                    "quarantined": True,
                    "capability_revocation": revoke_note,
                    "reason": context.get("reason"),
                }
            )

        return {"success": True, "quarantined": True, "capability_revocation": revoke_note}

    # ------------------------------------------------------------------
    # ISOLATE
    # ------------------------------------------------------------------

    def _isolate(self, agent_id, context, request_id, audit_logger, parent_nodes):
        logger.critical(
            f"[SOAR] ISOLATE — full isolation of agent '{agent_id}'"
        )
        self.quarantined_agents.add(agent_id)

        # Taint provenance if tracker and context are available
        if self.provenance_tracker and context and "provenance_result" in context:
            prov_id = context["provenance_result"].get("prov_id")
            if prov_id:
                self.provenance_tracker.mark_tainted(prov_id)

        # Host process termination logic
        term_note = "No process termination executed."
        if "trifecta" in agent_id.lower():
            term_note = self._terminate_agent_on_port(int(os.getenv("ADK_PORT", "8000")))
            logger.critical(f"[SOAR] Process termination run for agent '{agent_id}': {term_note}")

        rollback = None
        if self.sandbox:
            rollback = self.sandbox.recover_clean_state()

        revoke_note = self._revoke_all_capabilities(agent_id)

        if audit_logger:
            audit_logger.log_event(
                request_id=request_id or "soar",
                timestamp=time.time(),
                event_type="SOAR_ISOLATE",
                agent_id=agent_id,
                source="soar",
                destination=agent_id,
                parent_nodes=parent_nodes or [],
                event_data={
                    "action": "ISOLATE",
                    "quarantined": True,
                    "wasm_rollback": rollback,
                    "capability_revocation": revoke_note,
                    "process_termination": term_note,
                    "reason": context.get("reason"),
                    "security_incident": True,
                }
            )

        return {
            "success": True,
            "quarantined": True,
            "wasm_rollback": rollback,
            "capability_revocation": revoke_note,
            "process_termination": term_note,
            "security_incident_recorded": True,
        }

    # ------------------------------------------------------------------
    # MONITOR
    # ------------------------------------------------------------------

    def _monitor(self, agent_id, context, request_id, audit_logger, parent_nodes):
        logger.info(
            f"[SOAR] MONITOR — flagging agent '{agent_id}' for elevated scrutiny."
        )
        if audit_logger:
            audit_logger.log_event(
                request_id=request_id or "soar",
                timestamp=time.time(),
                event_type="SOAR_MONITOR",
                agent_id=agent_id,
                source="soar",
                destination=agent_id,
                parent_nodes=parent_nodes or [],
                event_data={
                    "action": "MONITOR",
                    "reason": context.get("reason"),
                    "risk_level": context.get("risk_level"),
                }
            )
        return {"success": True, "monitoring": True}

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _revoke_all_capabilities(self, agent_id: str) -> str:
        """
        Revokes any tracked capability for this agent using CapabilityManager.
        """
        if self.capability_manager is None:
            return "No capability manager available — revocation skipped."
        
        # Call the DB-backed agent revocation method
        self.capability_manager.revoke_agent(agent_id)
        logger.info(f"[SOAR] Capability revocation completed for agent '{agent_id}' in CapabilityManager")
        return f"Revocation marker placed for agent '{agent_id}' in CapabilityManager DB."

    def _terminate_agent_on_port(self, port: int) -> str:
        import shutil
        import subprocess

        if isinstance(port, bool) or not isinstance(port, int) or not (1 <= port <= 65535):
            return f"Refused invalid port for process termination: {port!r}."

        netstat_bin = shutil.which("netstat")
        taskkill_bin = shutil.which("taskkill")
        if not netstat_bin or not taskkill_bin:
            return f"Host process termination unavailable on this platform for port {port}."

        try:
            output = subprocess.check_output(
                [netstat_bin, "-aon"],
                shell=False,
                timeout=5,
                stderr=subprocess.DEVNULL,
            ).decode(errors="replace")
            port_marker = f":{port}"
            pids: set[int] = set()
            for line in output.splitlines():
                parts = line.split()
                if len(parts) < 5:
                    continue
                local_addr = parts[1]
                if local_addr.endswith(port_marker) and parts[-1].isdigit():
                    pid = int(parts[-1])
                    if pid > 0:
                        pids.add(pid)

            terminated_count = 0
            for pid in sorted(pids):
                subprocess.run(
                    [taskkill_bin, "/F", "/PID", str(pid)],
                    shell=False,
                    timeout=5,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=False,
                )
                terminated_count += 1
            return f"Terminated {terminated_count} host processes listening on port {port}."
        except Exception as e:
            return f"Failed process termination on port {port}: {e}"

    def _record_incident(self, agent_id: str, result: dict):
        if agent_id not in self._incident_log:
            self._incident_log[agent_id] = []
        self._incident_log[agent_id].append(result)

    def get_incident_history(self, agent_id: str) -> list:
        return self._incident_log.get(agent_id, [])
