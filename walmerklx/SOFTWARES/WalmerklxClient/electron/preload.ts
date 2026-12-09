import { contextBridge, ipcRenderer } from 'electron';

export interface IPCResult<T = unknown> {
  success: boolean;
  data?: T;
  error?: string;
  statusCode?: number;
}

const api = {
  // System Health & Status
  getHealth: (): Promise<IPCResult> => ipcRenderer.invoke('api:getHealth'),
  getSystemStatus: (): Promise<IPCResult> => ipcRenderer.invoke('api:getSystemStatus'),

  // Agents & Swarms
  getAgents: (): Promise<IPCResult> => ipcRenderer.invoke('api:getAgents'),
  getSwarms: (): Promise<IPCResult> => ipcRenderer.invoke('api:getSwarms'),
  getTrustMatrix: (): Promise<IPCResult> => ipcRenderer.invoke('api:getTrustMatrix'),
  getAgentTrust: (agentId: string): Promise<IPCResult> => ipcRenderer.invoke('api:getAgentTrust', agentId),

  // Governance & Policy
  getToolRegistry: (): Promise<IPCResult> => ipcRenderer.invoke('api:getToolRegistry'),
  evaluatePolicy: (payload: unknown): Promise<IPCResult> => ipcRenderer.invoke('api:evaluatePolicy', payload),
  
  // Gateways, Limits & Circuit Breakers
  getTokenBudget: (agentId: string): Promise<IPCResult> => ipcRenderer.invoke('api:getTokenBudget', agentId),
  updateTokenBudget: (agentId: string, budget: unknown): Promise<IPCResult> => ipcRenderer.invoke('api:updateTokenBudget', agentId, budget),
  getCircuitBreakers: (): Promise<IPCResult> => ipcRenderer.invoke('api:getCircuitBreakers'),
  resetCircuitBreaker: (agentId: string): Promise<IPCResult> => ipcRenderer.invoke('api:resetCircuitBreaker', agentId),
  getShadowAgents: (): Promise<IPCResult> => ipcRenderer.invoke('api:getShadowAgents'),
  clearShadowAgents: (): Promise<IPCResult> => ipcRenderer.invoke('api:clearShadowAgents'),

  // SOAR & Containment
  getQuarantined: (): Promise<IPCResult> => ipcRenderer.invoke('api:getQuarantined'),
  quarantineAgent: (agentId: string, reason?: string): Promise<IPCResult> => ipcRenderer.invoke('api:quarantineAgent', agentId, reason),
  releaseAgent: (agentId: string): Promise<IPCResult> => ipcRenderer.invoke('api:releaseAgent', agentId),
  executeSoar: (payload: unknown): Promise<IPCResult> => ipcRenderer.invoke('api:executeSoar', payload),

  // DLP Scanner
  scanDlp: (text: string, secrecyLevel?: string): Promise<IPCResult> => ipcRenderer.invoke('api:scanDlp', text, secrecyLevel),
  redactDlp: (text: string, secrecyLevel?: string): Promise<IPCResult> => ipcRenderer.invoke('api:redactDlp', text, secrecyLevel),

  // Cryptographic Capability & Delegation
  issueCapability: (payload: unknown): Promise<IPCResult> => ipcRenderer.invoke('api:issueCapability', payload),
  verifyCapability: (signedCap: unknown): Promise<IPCResult> => ipcRenderer.invoke('api:verifyCapability', signedCap),
  revokeCapability: (payload: unknown): Promise<IPCResult> => ipcRenderer.invoke('api:revokeCapability', payload),
  delegateCapability: (payload: unknown): Promise<IPCResult> => ipcRenderer.invoke('api:delegateCapability', payload),
  verifyCapabilityZK: (zkToken: string): Promise<IPCResult> => ipcRenderer.invoke('api:verifyCapabilityZK', zkToken),

  // Zero-Trust Interception & Connection
  interceptRequest: (req: unknown): Promise<IPCResult> => ipcRenderer.invoke('api:interceptRequest', req),
  runProtectedScenario: (body: unknown): Promise<IPCResult> => ipcRenderer.invoke('api:runProtectedScenario', body),

  // Merkle DAG & Forensic Audit
  getDagEvents: (params?: unknown): Promise<IPCResult> => ipcRenderer.invoke('api:getDagEvents', params),
  verifyDag: (): Promise<IPCResult> => ipcRenderer.invoke('api:verifyDag'),
  traceRequest: (requestId: string): Promise<IPCResult> => ipcRenderer.invoke('api:traceRequest', requestId),
  getMerkleProof: (nodeId: string): Promise<IPCResult> => ipcRenderer.invoke('api:getMerkleProof', nodeId),
  exportAuditLogs: (format?: string): Promise<IPCResult> => ipcRenderer.invoke('api:exportAuditLogs', format),

  // Attack Benchmarks
  getAttacks: (): Promise<IPCResult> => ipcRenderer.invoke('api:getAttacks'),
  simulateAttack: (payload: unknown): Promise<IPCResult> => ipcRenderer.invoke('api:simulateAttack', payload),

  // Provenance
  getAgentProvenance: (agentId: string): Promise<IPCResult> => ipcRenderer.invoke('api:getAgentProvenance', agentId),
  getProvenanceLineage: (provId: string): Promise<IPCResult> => ipcRenderer.invoke('api:getProvenanceLineage', provId),
  taintProvenanceNode: (provId: string): Promise<IPCResult> => ipcRenderer.invoke('api:taintProvenanceNode', provId),

  // App Metadata & Config
  getAppVersion: (): Promise<string> => ipcRenderer.invoke('app:getVersion'),
  getBackendUrls: (): Promise<{ meshUrl: string; playgroundUrl: string; wsUrl: string }> => ipcRenderer.invoke('app:getBackendUrls'),
  setBackendUrls: (urls: { meshUrl?: string; playgroundUrl?: string; wsUrl?: string }): Promise<IPCResult> => ipcRenderer.invoke('app:setBackendUrls', urls),

  // Setup Wizard & Native OS integration
  isSetupMode: (): Promise<boolean> => ipcRenderer.invoke('app:isSetupMode'),
  selectDirectory: (defaultPath?: string): Promise<IPCResult<string>> => ipcRenderer.invoke('app:selectDirectory', defaultPath),
  finishSetup: (config?: unknown): Promise<IPCResult> => ipcRenderer.invoke('app:finishSetup', config),
};

contextBridge.exposeInMainWorld('walmerklxAPI', api);
export type WalmerklxAPI = typeof api;
