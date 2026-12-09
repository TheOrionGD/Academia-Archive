import { apiClient } from './apiClient';
import { wsService } from './websocketService';

export interface SystemCapability {
  id: string;
  category: 'IDENTITY' | 'POLICY' | 'GATEWAY' | 'AUDIT' | 'SOAR' | 'AGENTS' | 'TELEMETRY';
  name: string;
  description: string;
  supported: boolean;
  endpoint: string;
  sourceOfTruth: string;
  details?: Record<string, unknown>;
}

export interface DiscoveredSystemInfo {
  timestamp: number;
  isMeshOnline: boolean;
  isPlaygroundOnline: boolean;
  sidecarIdentity: string;
  caCertValid: boolean;
  dagIntegrity: string;
  activeSwarmsCount: number;
  activeSubagentsCount: number;
  registeredToolsCount: number;
  quarantinedCount: number;
  capabilities: SystemCapability[];
  rawLayers: Record<string, string>;
}

class DiscoveryService {
  private lastDiscoveredInfo: DiscoveredSystemInfo | null = null;
  private isScanning = false;

  public async discover(): Promise<DiscoveredSystemInfo> {
    if (this.isScanning && this.lastDiscoveredInfo) {
      return this.lastDiscoveredInfo;
    }
    this.isScanning = true;

    try {
      const [healthRes, statusRes, agentsRes, toolsRes] = await Promise.all([
        apiClient.getHealth(),
        apiClient.getSystemStatus(),
        apiClient.getAgents(),
        apiClient.getToolRegistry(),
      ]);

      const isMeshOnline = healthRes.success && healthRes.data?.status === 'Walmerklx Proxy Active';
      const isPlaygroundOnline = agentsRes.success;

      const layers = statusRes.data?.layers || {};
      const tools = toolsRes.data?.tools || {};
      const agents = agentsRes.data?.agents || [];
      const totalSubagents = agents.reduce((acc, a) => acc + (a.subagents ? a.subagents.length : 0), 0);

      const capabilities: SystemCapability[] = [
        {
          id: 'mtls_identity',
          category: 'IDENTITY',
          name: 'mTLS & SPIFFE Workload PKI',
          description: 'Cryptographic X.509 client certificate and SPIFFE DID attestation',
          supported: layers.identity_mtls === 'OPERATIONAL' || Boolean(statusRes.data?.ca_cert_valid),
          endpoint: '/api/system/status',
          sourceOfTruth: 'Mesh/src/mesh/cert_manager.py',
        },
        {
          id: 'ed25519_capability',
          category: 'IDENTITY',
          name: 'Ed25519 Cryptographic Capability Tokens',
          description: 'Hierarchical attenuated capability issuance, delegation & verification',
          supported: layers.capability_delegation === 'OPERATIONAL',
          endpoint: '/api/capability/issue',
          sourceOfTruth: 'Mesh/src/mesh/capability.py',
        },
        {
          id: 'zk_delegation',
          category: 'IDENTITY',
          name: 'Zero-Knowledge Delegation (BN254)',
          description: 'NIZKPoK non-interactive zero-knowledge delegation over BN254 curve',
          supported: true,
          endpoint: '/api/capability/verify-zk',
          sourceOfTruth: 'Mesh/src/mesh/delegation.py',
        },
        {
          id: 'difc_opa',
          category: 'POLICY',
          name: 'OPA Rego DIFC Security Lattice',
          description: 'Decentralized Information Flow Control lattice secrecy & integrity rules',
          supported: layers.difc_opa_lattice === 'OPERATIONAL',
          endpoint: '/api/policy/evaluate',
          sourceOfTruth: 'Mesh/policies/difc_lattice.rego',
        },
        {
          id: 'tool_registry',
          category: 'POLICY',
          name: 'DIFC Tool Security Registry',
          description: 'Tool clearance mappings with required integrity and max secrecy',
          supported: Object.keys(tools).length > 0,
          endpoint: '/api/policy/tool-registry',
          sourceOfTruth: 'Mesh/policies/tool_registry.json',
        },
        {
          id: 'token_limiter',
          category: 'GATEWAY',
          name: 'Token-Bucket Budget & Rate Limiter',
          description: 'Enforces max RPM, TPM, and hourly USD budgets per agent',
          supported: layers.token_limiter === 'OPERATIONAL',
          endpoint: '/api/mesh/token-budget/{agent_id}',
          sourceOfTruth: 'Mesh/src/gateway/token_limiter.py',
        },
        {
          id: 'circuit_breaker',
          category: 'GATEWAY',
          name: 'Inter-Agent Circuit Breaker',
          description: 'CLOSED, OPEN, HALF-OPEN state machine with cycle detection',
          supported: layers.circuit_breaker === 'OPERATIONAL',
          endpoint: '/api/mesh/circuit-breakers',
          sourceOfTruth: 'Mesh/src/gateway/circuit_breaker.py',
        },
        {
          id: 'dlp_scrubber',
          category: 'GATEWAY',
          name: 'Data Loss Prevention (DLP) & Secret Scrubber',
          description: 'Detects and redacts API keys, credentials, PII, and financial data',
          supported: layers.dlp_scrubber === 'OPERATIONAL',
          endpoint: '/api/mesh/dlp/scan',
          sourceOfTruth: 'Mesh/src/security/dlp.py',
        },
        {
          id: 'shadow_discovery',
          category: 'GATEWAY',
          name: 'Zero Ambient Authority Shadow Trap',
          description: 'Detects and isolates unauthorized agents attempting ambient access',
          supported: layers.shadow_discovery === 'OPERATIONAL',
          endpoint: '/api/mesh/shadow-agents',
          sourceOfTruth: 'Mesh/src/mesh/shadow_discovery.py',
        },
        {
          id: 'soar_containment',
          category: 'SOAR',
          name: 'Automated SOAR Blast-Radius Isolation',
          description: 'Instantly severs inter-agent channels and enforces quarantine',
          supported: layers.soar_orchestrator === 'OPERATIONAL',
          endpoint: '/api/soar/quarantine',
          sourceOfTruth: 'Mesh/src/soar/response.py',
        },
        {
          id: 'merkle_dag',
          category: 'AUDIT',
          name: 'SHA3-256 Merkle DAG Cryptographic Ledger',
          description: 'Immutable flight recorder with parent XOR hashing and Merkle proofs',
          supported: layers.cryptographic_dag === 'OPERATIONAL' || statusRes.data?.dag_integrity === 'VALID',
          endpoint: '/dag/verify',
          sourceOfTruth: 'Mesh/src/audit/dag_logger.py',
        },
        {
          id: 'telemetry_ws',
          category: 'TELEMETRY',
          name: 'Real-Time Full-Duplex WebSocket Telemetry',
          description: 'Streams live intercept decisions, SIEM metrics, and SOAR alerts',
          supported: wsService.getConnected(),
          endpoint: '/ws/telemetry',
          sourceOfTruth: 'Mesh/src/main.py:ws_telemetry',
        },
      ];

      this.lastDiscoveredInfo = {
        timestamp: Date.now(),
        isMeshOnline,
        isPlaygroundOnline,
        sidecarIdentity: statusRes.data?.sidecar_identity || (isMeshOnline ? 'did:walmerklx:sidecar_1' : 'OFFLINE'),
        caCertValid: Boolean(statusRes.data?.ca_cert_valid),
        dagIntegrity: statusRes.data?.dag_integrity || 'UNVERIFIED',
        activeSwarmsCount: agents.length,
        activeSubagentsCount: totalSubagents,
        registeredToolsCount: Object.keys(tools).length || statusRes.data?.registered_tools_count || 0,
        quarantinedCount: statusRes.data?.quarantined_agents_count || 0,
        capabilities,
        rawLayers: layers,
      };

      return this.lastDiscoveredInfo;
    } finally {
      this.isScanning = false;
    }
  }

  public getLastInfo(): DiscoveredSystemInfo | null {
    return this.lastDiscoveredInfo;
  }
}

export const discoveryService = new DiscoveryService();
