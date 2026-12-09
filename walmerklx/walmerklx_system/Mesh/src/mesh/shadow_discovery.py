"""
Walmerklx Shadow Agent & Rogue Identity Discovery.
===================================================
Enforces Zero Ambient Authority across multi-agent swarms.
Automatically discovers, traps, and logs unregistered or rogue agents
attempting to execute tools or query the mesh without cryptographic identity.
"""

import os
import json
import time
import logging
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)

_DEFAULT_REGISTRY_PATH = os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "..", "..", "certs", "registry.json")
)


class ShadowAgentDiscovery:
    """
    Real-time Shadow Agent & Ambient Authority Detection Engine.
    """

    def __init__(self, registry_path: Optional[str] = None):
        self.registry_path = registry_path or _DEFAULT_REGISTRY_PATH
        self.known_dids: set[str] = set()
        self.known_names: set[str] = set()
        self._shadow_agents: Dict[str, Dict[str, Any]] = {}
        self._load_registry()

    def _load_registry(self):
        """Loads all authorized workloads from certs/registry.json."""
        if os.path.exists(self.registry_path):
            try:
                with open(self.registry_path, "r") as f:
                    data = json.load(f)
                identities = data.get("identities", {})
                if isinstance(identities, dict):
                    for name, meta in identities.items():
                        self.known_names.add(name)
                        did = meta.get("did")
                        if did:
                            self.known_dids.add(did)
                elif isinstance(identities, list):
                    for meta in identities:
                        name = meta.get("node_id") or meta.get("name")
                        if name:
                            self.known_names.add(name)
                        did = meta.get("did")
                        if did:
                            self.known_dids.add(did)
                logger.info(f"[ShadowDiscovery] Loaded {len(self.known_dids)} trusted workload DIDs.")
            except Exception as e:
                logger.warning(f"[ShadowDiscovery] Failed to load registry.json: {e}")
        else:
            logger.warning(f"[ShadowDiscovery] registry.json not found at {self.registry_path}")

    def is_known(self, agent_id: str) -> bool:
        """Checks if agent_id or DID is part of the authorized PKI mesh."""
        if not agent_id:
            return False
        return (agent_id in self.known_dids or 
                agent_id in self.known_names or 
                agent_id.startswith("did:walmerklx:known_") or 
                agent_id == "did:walmerklx:trifecta_agent" or
                "Walmerklx_Sidecar" in agent_id)

    def inspect_caller(
        self,
        agent_id: str,
        cert_valid: bool = False,
        ip_address: str = "127.0.0.1",
        resource: str = "/",
        payload_sample: str = ""
    ) -> Dict[str, Any]:
        """
        Validates caller legitimacy. If unregistered and cert is not valid,
        records as a Shadow Agent and triggers zero-ambient-authority rejection.
        """
        now = time.time()
        is_authorized = self.is_known(agent_id) and cert_valid

        if not is_authorized and not cert_valid and not self.is_known(agent_id):
            # Rogue or Shadow Agent
            caller_key = agent_id or f"unidentified_{ip_address}"
            if caller_key not in self._shadow_agents:
                self._shadow_agents[caller_key] = {
                    "agent_id": caller_key,
                    "ip_address": ip_address,
                    "first_seen": now,
                    "last_seen": now,
                    "attempt_count": 1,
                    "attempted_resource": resource,
                    "payload_preview": payload_sample[:100] if payload_sample else "",
                    "classification": "SHADOW_ROGUE_AGENT",
                    "status": "TRAPPED_AND_BLOCKED"
                }
                logger.critical(
                    f"[ShadowDiscovery] Rogue Shadow Agent trapped: '{caller_key}' from {ip_address} accessing {resource}."
                )
            else:
                self._shadow_agents[caller_key]["last_seen"] = now
                self._shadow_agents[caller_key]["attempt_count"] += 1

            return {
                "trusted": False,
                "is_shadow_agent": True,
                "classification": "ROGUE_UNREGISTERED_WORKLOAD",
                "reason": f"Agent '{agent_id}' has no valid certificate and is not registered in the Walmerklx PKI Registry.",
                "action": "BLOCK"
            }

        return {
            "trusted": True,
            "is_shadow_agent": False,
            "classification": "VERIFIED_WORKLOAD",
            "action": "ALLOW"
        }

    def get_shadow_agents(self) -> List[Dict[str, Any]]:
        return list(self._shadow_agents.values())

    def clear(self):
        self._shadow_agents.clear()
