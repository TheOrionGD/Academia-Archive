import type {
  HealthResponse,
  SystemStatusResponse,
  SwarmAgent,
  TrustMatrixItem,
  ToolSecurityLabel,
  CircuitBreakerState,
  TokenBudgetMetrics,
  ShadowAgentItem,
  DagEventNode,
  DagVerifyResult,
  InterceptDecision,
  AttackDefinition,
} from '../types';

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  statusCode?: number;
  traceId?: string;
}

function generateHex(byteLength: number): string {
  const bytes = new Uint8Array(byteLength);
  if (typeof crypto !== 'undefined' && typeof crypto.getRandomValues === 'function') {
    crypto.getRandomValues(bytes);
  } else {
    for (let i = 0; i < byteLength; i += 1) {
      bytes[i] = Math.floor(Math.random() * 256);
    }
  }
  return Array.from(bytes, (b) => b.toString(16).padStart(2, '0')).join('');
}

function createTraceContext(): { traceId: string; traceparent: string } {
  const traceId = generateHex(16);
  const spanId = generateHex(8);
  return {
    traceId,
    traceparent: `00-${traceId}-${spanId}-01`,
  };
}

// Window declaration for TypeScript
declare global {
  interface Window {
    walmerklxAPI?: {
      getHealth: () => Promise<ApiResponse<HealthResponse>>;
      getSystemStatus: () => Promise<ApiResponse<SystemStatusResponse>>;
      getAgents: () => Promise<ApiResponse<{ agents: SwarmAgent[]; total_agents: number }>>;
      getSwarms: () => Promise<ApiResponse<{ total_swarms: number; total_subagents: number; swarms: string[] }>>;
      getTrustMatrix: () => Promise<ApiResponse<{ trust_matrix: TrustMatrixItem[] }>>;
      getAgentTrust: (agentId: string) => Promise<ApiResponse<Record<string, unknown>>>;
      getToolRegistry: () => Promise<ApiResponse<{ tools: Record<string, ToolSecurityLabel> }>>;
      evaluatePolicy: (payload: unknown) => Promise<ApiResponse<Record<string, unknown>>>;
      getTokenBudget: (agentId: string) => Promise<ApiResponse<TokenBudgetMetrics>>;
      updateTokenBudget: (agentId: string, budget: unknown) => Promise<ApiResponse<unknown>>;
      getCircuitBreakers: () => Promise<ApiResponse<{ circuits: Record<string, CircuitBreakerState> }>>;
      resetCircuitBreaker: (agentId: string) => Promise<ApiResponse<{ status: string; circuit: unknown }>>;
      getShadowAgents: () => Promise<ApiResponse<ShadowAgentItem[]>>;
      clearShadowAgents: () => Promise<ApiResponse<{ status: string }>>;
      getQuarantined: () => Promise<ApiResponse<{ quarantined_agents: string[] }>>;
      quarantineAgent: (agentId: string, reason?: string) => Promise<ApiResponse<unknown>>;
      releaseAgent: (agentId: string) => Promise<ApiResponse<unknown>>;
      executeSoar: (payload: unknown) => Promise<ApiResponse<unknown>>;
      scanDlp: (text: string, secrecyLevel?: string) => Promise<ApiResponse<unknown>>;
      redactDlp: (text: string, secrecyLevel?: string) => Promise<ApiResponse<unknown>>;
      issueCapability: (payload: unknown) => Promise<ApiResponse<unknown>>;
      verifyCapability: (signedCap: unknown) => Promise<ApiResponse<unknown>>;
      revokeCapability: (payload: unknown) => Promise<ApiResponse<unknown>>;
      delegateCapability: (payload: unknown) => Promise<ApiResponse<unknown>>;
      verifyCapabilityZK: (zkToken: string) => Promise<ApiResponse<unknown>>;
      interceptRequest: (req: unknown) => Promise<ApiResponse<InterceptDecision>>;
      runProtectedScenario: (body: unknown) => Promise<ApiResponse<unknown>>;
      getDagEvents: (params?: unknown) => Promise<ApiResponse<{ count: number; events: DagEventNode[] }>>;
      verifyDag: () => Promise<ApiResponse<DagVerifyResult>>;
      traceRequest: (requestId: string) => Promise<ApiResponse<{ request_id: string; trace: unknown[] }>>;
      getMerkleProof: (nodeId: string) => Promise<ApiResponse<unknown>>;
      exportAuditLogs: (format?: string) => Promise<ApiResponse<unknown>>;
      getAttacks: () => Promise<ApiResponse<{ attacks: AttackDefinition[] }>>;
      simulateAttack: (payload: unknown) => Promise<ApiResponse<unknown>>;
      getAgentProvenance: (agentId: string) => Promise<ApiResponse<unknown>>;
      getProvenanceLineage: (provId: string) => Promise<ApiResponse<unknown>>;
      taintProvenanceNode: (provId: string) => Promise<ApiResponse<unknown>>;
      getAppVersion: () => Promise<string>;
      getBackendUrls: () => Promise<{ meshUrl: string; playgroundUrl: string; wsUrl: string }>;
      setBackendUrls: (urls: { meshUrl?: string; playgroundUrl?: string; wsUrl?: string }) => Promise<ApiResponse<unknown>>;
      isSetupMode: () => Promise<boolean>;
      selectDirectory: (defaultPath?: string) => Promise<ApiResponse<string>>;
      finishSetup: (config?: unknown) => Promise<ApiResponse<unknown>>;
    };
  }
}

class ApiClient {
  private meshBaseUrl = 'http://127.0.0.1:8002';
  private playgroundBaseUrl = 'http://127.0.0.1:8000';

  constructor() {
    this.initUrls();
  }

  private async initUrls() {
    if (window.walmerklxAPI) {
      try {
        const urls = await window.walmerklxAPI.getBackendUrls();
        if (urls.meshUrl) this.meshBaseUrl = urls.meshUrl;
        if (urls.playgroundUrl) this.playgroundBaseUrl = urls.playgroundUrl;
      } catch {
        // use defaults
      }
    }
  }

  public setUrls(meshUrl?: string, playgroundUrl?: string) {
    if (meshUrl) this.meshBaseUrl = meshUrl;
    if (playgroundUrl) this.playgroundBaseUrl = playgroundUrl;
    if (window.walmerklxAPI) {
      window.walmerklxAPI.setBackendUrls({ meshUrl, playgroundUrl });
    }
  }

  public getUrls() {
    return {
      meshUrl: this.meshBaseUrl,
      playgroundUrl: this.playgroundBaseUrl,
    };
  }

  // Generic direct HTTP fallback when running outside Electron
  private async directFetch<T>(
    baseUrl: string,
    endpoint: string,
    options: { method?: string; body?: unknown; headers?: Record<string, string> } = {}
  ): Promise<ApiResponse<T>> {
    const url = `${baseUrl}${endpoint.startsWith('/') ? endpoint : '/' + endpoint}`;
    const trace = createTraceContext();
    try {
      const headers: Record<string, string> = {
        Accept: 'application/json',
        traceparent: trace.traceparent,
        'X-Trace-Id': trace.traceId,
        ...(options.headers || {}),
      };
      if (options.body) {
        headers['Content-Type'] = 'application/json';
      }

      const res = await fetch(url, {
        method: options.method || 'GET',
        headers,
        body: options.body ? JSON.stringify(options.body) : undefined,
      });

      let json: unknown = null;
      try {
        json = await res.json();
      } catch {
        json = null;
      }

      if (res.ok) {
        return { success: true, data: json as T, statusCode: res.status, traceId: trace.traceId };
      } else {
        const errorDetail =
          json && typeof json === 'object'
            ? (json as Record<string, unknown>).detail || (json as Record<string, unknown>).error || JSON.stringify(json)
            : `HTTP ${res.status}: ${res.statusText}`;
        return { success: false, error: String(errorDetail), statusCode: res.status, data: json as T, traceId: trace.traceId };
      }
    } catch (err) {
      return {
        success: false,
        error: err instanceof Error ? err.message : 'Network failure',
        statusCode: 0,
        traceId: trace.traceId,
      };
    }
  }

  // System
  async getHealth(): Promise<ApiResponse<HealthResponse>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.getHealth();
    return this.directFetch<HealthResponse>(this.meshBaseUrl, '/health');
  }

  async getSystemStatus(): Promise<ApiResponse<SystemStatusResponse>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.getSystemStatus();
    return this.directFetch<SystemStatusResponse>(this.meshBaseUrl, '/api/system/status');
  }

  // Agents
  async getAgents(): Promise<ApiResponse<{ agents: SwarmAgent[]; total_agents: number }>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.getAgents();
    // Try playground first
    const res = await this.directFetch<{ agents: SwarmAgent[]; total_agents: number }>(this.playgroundBaseUrl, '/api/agents');
    if (res.success) return res;
    // Fallback to mesh
    const meshRes = await this.directFetch<{ total_swarms: number; total_subagents: number; swarms: string[] }>(this.meshBaseUrl, '/api/mesh/swarms');
    if (meshRes.success && meshRes.data) {
      const swarms: SwarmAgent[] = meshRes.data.swarms.map((s, idx) => ({
        id: `swarm_${idx + 1}`,
        name: s,
        tagline: 'Monitored Mesh Swarm',
        subagent_count: 10,
        subagents: [],
        badge_color: 'cyan',
        icon: '🛡️',
      }));
      return { success: true, data: { agents: swarms, total_agents: swarms.length } };
    }
    return res;
  }

  async getTrustMatrix(): Promise<ApiResponse<{ trust_matrix: TrustMatrixItem[] }>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.getTrustMatrix();
    return this.directFetch<{ trust_matrix: TrustMatrixItem[] }>(this.meshBaseUrl, '/api/trust-matrix');
  }

  async getAgentTrust(agentId: string): Promise<ApiResponse<Record<string, unknown>>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.getAgentTrust(agentId);
    return this.directFetch(this.meshBaseUrl, `/api/trust/${encodeURIComponent(agentId)}`);
  }

  // Governance & Policy
  async getToolRegistry(): Promise<ApiResponse<{ tools: Record<string, ToolSecurityLabel> }>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.getToolRegistry();
    return this.directFetch<{ tools: Record<string, ToolSecurityLabel> }>(this.meshBaseUrl, '/api/policy/tool-registry');
  }

  async evaluatePolicy(payload: unknown): Promise<ApiResponse<Record<string, unknown>>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.evaluatePolicy(payload);
    return this.directFetch(this.meshBaseUrl, '/api/policy/evaluate', { method: 'POST', body: payload });
  }

  // Token limits & Circuit Breakers
  async getTokenBudget(agentId: string): Promise<ApiResponse<TokenBudgetMetrics>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.getTokenBudget(agentId);
    return this.directFetch<TokenBudgetMetrics>(this.meshBaseUrl, `/api/mesh/token-budget/${encodeURIComponent(agentId)}`);
  }

  async updateTokenBudget(agentId: string, budget: unknown): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.updateTokenBudget(agentId, budget);
    return this.directFetch(this.meshBaseUrl, `/api/mesh/token-budget/${encodeURIComponent(agentId)}`, { method: 'POST', body: budget });
  }

  async getCircuitBreakers(): Promise<ApiResponse<{ circuits: Record<string, CircuitBreakerState> }>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.getCircuitBreakers();
    return this.directFetch<{ circuits: Record<string, CircuitBreakerState> }>(this.meshBaseUrl, '/api/mesh/circuit-breakers');
  }

  async resetCircuitBreaker(agentId: string): Promise<ApiResponse<{ status: string; circuit: unknown }>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.resetCircuitBreaker(agentId);
    return this.directFetch<{ status: string; circuit: unknown }>(this.meshBaseUrl, `/api/mesh/circuit-breakers/reset/${encodeURIComponent(agentId)}`, { method: 'POST' });
  }

  // Shadow Agents
  async getShadowAgents(): Promise<ApiResponse<ShadowAgentItem[]>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.getShadowAgents();
    return this.directFetch<ShadowAgentItem[]>(this.meshBaseUrl, '/api/mesh/shadow-agents');
  }

  async clearShadowAgents(): Promise<ApiResponse<{ status: string }>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.clearShadowAgents();
    return this.directFetch<{ status: string }>(this.meshBaseUrl, '/api/mesh/shadow-agents/clear', { method: 'POST' });
  }

  // SOAR
  async getQuarantined(): Promise<ApiResponse<{ quarantined_agents: string[] }>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.getQuarantined();
    return this.directFetch<{ quarantined_agents: string[] }>(this.meshBaseUrl, '/api/soar/quarantined');
  }

  async quarantineAgent(agentId: string, reason?: string): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.quarantineAgent(agentId, reason);
    return this.directFetch(this.meshBaseUrl, '/api/soar/quarantine', { method: 'POST', body: { agent_id: agentId, reason: reason || 'Manual quarantine from UI' } });
  }

  async releaseAgent(agentId: string): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.releaseAgent(agentId);
    return this.directFetch(this.meshBaseUrl, '/api/soar/release', { method: 'POST', body: { agent_id: agentId } });
  }

  async executeSoar(payload: unknown): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.executeSoar(payload);
    return this.directFetch(this.meshBaseUrl, '/api/soar/execute', { method: 'POST', body: payload });
  }

  // DLP
  async scanDlp(text: string, secrecyLevel?: string): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.scanDlp(text, secrecyLevel);
    return this.directFetch(this.meshBaseUrl, '/api/mesh/dlp/scan', { method: 'POST', body: { text, secrecy_level: secrecyLevel || 'INTERNAL' } });
  }

  async redactDlp(text: string, secrecyLevel?: string): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.redactDlp(text, secrecyLevel);
    return this.directFetch(this.meshBaseUrl, '/api/mesh/dlp/redact', { method: 'POST', body: { text, secrecy_level: secrecyLevel || 'INTERNAL' } });
  }

  // Capability
  async issueCapability(payload: unknown): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.issueCapability(payload);
    return this.directFetch(this.meshBaseUrl, '/api/capability/issue', { method: 'POST', body: payload });
  }

  async verifyCapability(signedCap: unknown): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.verifyCapability(signedCap);
    return this.directFetch(this.meshBaseUrl, '/api/capability/verify', { method: 'POST', body: { signed_cap: signedCap } });
  }

  async revokeCapability(payload: unknown): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.revokeCapability(payload);
    return this.directFetch(this.meshBaseUrl, '/api/capability/revoke', { method: 'POST', body: payload });
  }

  async delegateCapability(payload: unknown): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.delegateCapability(payload);
    return this.directFetch(this.meshBaseUrl, '/api/capability/delegate', { method: 'POST', body: payload });
  }

  async verifyCapabilityZK(zkToken: string): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.verifyCapabilityZK(zkToken);
    return this.directFetch(this.meshBaseUrl, '/api/capability/verify-zk', { method: 'POST', body: { zk_token: zkToken } });
  }

  // Intercept & Connect
  async interceptRequest(req: unknown): Promise<ApiResponse<InterceptDecision>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.interceptRequest(req);
    return this.directFetch<InterceptDecision>(this.meshBaseUrl, '/intercept', { method: 'POST', body: req });
  }

  // DAG & Audit
  async getDagEvents(params?: { limit?: number; offset?: number; agent_id?: string; event_type?: string }): Promise<ApiResponse<{ count: number; events: DagEventNode[] }>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.getDagEvents(params);
    let q = '';
    if (params) {
      const searchParams = new URLSearchParams();
      if (params.limit) searchParams.set('limit', String(params.limit));
      if (params.offset) searchParams.set('offset', String(params.offset));
      if (params.agent_id) searchParams.set('agent_id', params.agent_id);
      if (params.event_type) searchParams.set('event_type', params.event_type);
      q = `?${searchParams.toString()}`;
    }
    return this.directFetch<{ count: number; events: DagEventNode[] }>(this.meshBaseUrl, `/api/dag/events${q}`);
  }

  async verifyDag(): Promise<ApiResponse<DagVerifyResult>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.verifyDag();
    return this.directFetch<DagVerifyResult>(this.meshBaseUrl, '/dag/verify');
  }

  async traceRequest(requestId: string): Promise<ApiResponse<{ request_id: string; trace: unknown[] }>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.traceRequest(requestId);
    return this.directFetch(this.meshBaseUrl, `/dag/trace/${encodeURIComponent(requestId)}`);
  }

  async getMerkleProof(nodeId: string): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.getMerkleProof(nodeId);
    return this.directFetch(this.meshBaseUrl, `/api/dag/merkle-proof/${encodeURIComponent(nodeId)}`);
  }

  async exportAuditLogs(format: string = 'json'): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.exportAuditLogs(format);
    return this.directFetch(this.meshBaseUrl, `/api/flight-recorder/export?format=${encodeURIComponent(format)}`);
  }

  // Attacks
  async getAttacks(): Promise<ApiResponse<{ attacks: AttackDefinition[] }>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.getAttacks();
    return this.directFetch<{ attacks: AttackDefinition[] }>(this.meshBaseUrl, '/api/attacks');
  }

  async simulateAttack(payload: unknown): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.simulateAttack(payload);
    return this.directFetch(this.meshBaseUrl, '/api/attacks/simulate', { method: 'POST', body: payload });
  }

  // Provenance
  async getAgentProvenance(agentId: string): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.getAgentProvenance(agentId);
    return this.directFetch(this.meshBaseUrl, `/api/provenance/agent/${encodeURIComponent(agentId)}`);
  }

  async getProvenanceLineage(provId: string): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.getProvenanceLineage(provId);
    return this.directFetch(this.meshBaseUrl, `/api/provenance/lineage/${encodeURIComponent(provId)}`);
  }

  async taintProvenanceNode(provId: string): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.taintProvenanceNode(provId);
    return this.directFetch(this.meshBaseUrl, `/api/provenance/taint/${encodeURIComponent(provId)}`, { method: 'POST' });
  }

  // Setup Wizard Integration
  async isSetupMode(): Promise<boolean> {
    if (window.walmerklxAPI) return window.walmerklxAPI.isSetupMode();
    const params = new URLSearchParams(window.location.search);
    return params.get('mode') === 'setup' || window.location.hash === '#setup';
  }

  async selectDirectory(defaultPath?: string): Promise<ApiResponse<string>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.selectDirectory(defaultPath);
    return { success: false, error: 'Native directory picker requires desktop application runtime' };
  }

  async finishSetup(config?: unknown): Promise<ApiResponse<unknown>> {
    if (window.walmerklxAPI) return window.walmerklxAPI.finishSetup(config);
    return { success: true };
  }
}

export const apiClient = new ApiClient();
