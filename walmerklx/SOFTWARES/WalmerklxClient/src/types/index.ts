// Walmerklx Type Definitions strictly aligned with API_CONTRACT.txt

export type DegradationStatus = 'EMPTY' | 'UNAVAILABLE' | 'STALE' | 'DISCONNECTED' | 'UNVERIFIED';

export interface SystemStatusResponse {
  status: string;
  timestamp: number;
  sidecar_identity: string;
  ca_cert_valid: boolean;
  quarantined_agents_count: number;
  quarantined_agents: string[];
  dag_integrity: string;
  dag_events_count: number;
  registered_tools_count: number;
  layers: Record<string, string>;
}

export interface HealthResponse {
  status: string;
  components: Record<string, string>;
}

export interface SubagentMeta {
  id: string;
  name: string;
  role: string;
}

export interface SwarmAgent {
  id: string;
  name: string;
  tagline: string;
  subagent_count: number;
  subagents: SubagentMeta[];
  badge_color: string;
  icon: string;
  default_input?: Record<string, unknown>;
}

export interface TrustMatrixItem {
  agent_id: string;
  name?: string;
  role?: string;
  trust_score?: number;
  mean?: number;
  variance?: number;
  alpha?: number;
  beta?: number;
  quarantined?: boolean;
  status?: string;
}

export interface ToolSecurityLabel {
  required_integrity: string;
  max_secrecy_clearance: string;
}

export interface CircuitBreakerState {
  state: 'CLOSED' | 'OPEN' | 'HALF_OPEN' | 'HALF-OPEN';
  failure_count: number;
  consecutive_successes?: number;
  last_failure_timestamp?: number;
}

export interface TokenBudgetMetrics {
  agent_id: string;
  rpm: number;
  max_rpm: number;
  tpm: number;
  max_tpm: number;
  hourly_spend_usd: number;
  hourly_budget_usd: number;
}

export interface ShadowAgentItem {
  agent_id: string;
  detected_at: number;
  resource: string;
  reason: string;
}

export interface DagEventNode {
  node_id: string;
  request_id: string;
  timestamp: number;
  event_type: string;
  agent_id: string;
  source: string;
  destination: string;
  parent_nodes: string[];
  event_data: Record<string, unknown>;
  hash: string;
}

export interface DagVerifyResult {
  integrity: string;
  total: number;
  verified_nodes: number;
  corrupted_nodes: number;
}

export interface InterceptDecision {
  status: 'ALLOW' | 'DENY';
  decision_id: string;
  decision_node: string;
  latency_ms: number;
  prov_id: string;
  risk_level: string;
  opa_allow: boolean;
  entropy: number;
  drift: number;
  trust: number;
  wasm_output?: unknown;
  soar?: unknown;
}

export interface AttackDefinition {
  attack_id: string;
  name: string;
  attack_class: string;
  description: string;
  expected_mechanism: string;
  domain_title: string;
  domain_role: string;
  financial_impact: string;
  threat_level: string;
  payload_preview: string;
}

export interface TelemetryStreamEvent {
  event_id: string;
  request_id: string;
  timestamp: number;
  event_type: string;
  agent_id: string;
  source: string;
  destination: string;
  decision: 'ALLOW' | 'DENY';
  risk_level: string;
  risk_score: number;
  trust: number;
  entropy: number;
  drift: number;
  opa_allow: boolean;
  severity: string;
  reason: string;
  prov_id: string;
  soar_action: string;
  wasm?: unknown;
}

export interface ConfigFormField {
  name: string;
  label: string;
  type: 'string' | 'number' | 'boolean' | 'select' | 'textarea' | 'readonly';
  required?: boolean;
  defaultValue?: unknown;
  options?: { label: string; value: string }[];
  description?: string;
  min?: number;
  max?: number;
  step?: number;
  isSecret?: boolean;
}

export interface ConfigFormSection {
  id: string;
  title: string;
  description: string;
  fields: ConfigFormField[];
  submitEndpoint: string;
  method?: 'POST' | 'PUT';
  confirmationRequired?: boolean;
}
