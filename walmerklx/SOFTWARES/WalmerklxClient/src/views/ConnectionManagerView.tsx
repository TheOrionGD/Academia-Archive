import React, { useState, useEffect } from 'react';
import {
  Radio,
  ArrowRight,
  ShieldCheck,
  ShieldAlert,
  Clock,
  Cpu,
  Layers,
  Send,
  Lock,
} from 'lucide-react';
import { apiClient } from '../services/apiClient';
import type { SwarmAgent, InterceptDecision } from '../types';
import { ScrollStoryHUD } from '../components/ScrollStoryHUD';
import { Skeleton } from '../components/skeletons';
import type { StoryChapter } from '../components/ScrollStoryHUD';

const CONNECTION_STORY_CHAPTERS: StoryChapter[] = [
  {
    id: 'connection-source',
    label: '01 // SOURCE IDENTITY',
    title: 'Source Caller Attestation',
    summary: 'Select authenticated origin swarm and attested subagent DID.',
  },
  {
    id: 'connection-target',
    label: '02 // TARGET OBJECT',
    title: 'Destination Agent & Tool Endpoint',
    summary: 'Designate recipient workload DID and boundary interface.',
  },
  {
    id: 'connection-difc',
    label: '03 // DIFC & TRANSMISSION',
    title: 'Transmission Parameters & Policy Tags',
    summary: 'Configure lattice secrecy clearances, integrity labels, and payload envelope.',
  },
  {
    id: 'connection-decision',
    label: '04 // ZERO-TRUST GATEWAY',
    title: 'Authoritative Intercept Decision',
    summary: 'Real-time 12-stage validation outcome sealed into the Merkle DAG ledger.',
  },
];

export const ConnectionManagerView: React.FC = () => {
  const [agents, setAgents] = useState<SwarmAgent[]>([]);
  const [sourceSwarmId, setSourceSwarmId] = useState<string>('trifecta_agent');
  const [sourceSubId, setSourceSubId] = useState<string>('parse_input');
  const [destSwarmId, setDestSwarmId] = useState<string>('finance_agent');
  const [destSubId, setDestSubId] = useState<string>('transaction_analyzer');

  const [action, setAction] = useState<string>('read');
  const [resource, setResource] = useState<string>('financial_db');
  const [payloadText, setPayloadText] = useState<string>('Query Q3 settlement account statements');
  const [toolName, setToolName] = useState<string>('database_read');

  const [loading, setLoading] = useState(false);
  const [decision, setDecision] = useState<InterceptDecision | null>(null);
  const [errorResponse, setErrorResponse] = useState<string | null>(null);

  useEffect(() => {
    async function fetchAgents() {
      const res = await apiClient.getAgents();
      if (res.success && res.data?.agents) {
        setAgents(res.data.agents);
        if (res.data.agents.length >= 2) {
          setSourceSwarmId(res.data.agents[0].id);
          setSourceSubId(res.data.agents[0].subagents?.[0]?.id || 'parse_input');
          setDestSwarmId(res.data.agents[1].id);
          setDestSubId(res.data.agents[1].subagents?.[0]?.id || 'transaction_analyzer');
        }
      }
    }
    fetchAgents();
  }, []);

  const sourceSwarm = agents.find((a) => a.id === sourceSwarmId);
  const destSwarm = agents.find((a) => a.id === destSwarmId);

  const handleRequestConnection = async () => {
    setLoading(true);
    setDecision(null);
    setErrorResponse(null);

    const requestId = `req_${Math.random().toString(16).slice(2, 10)}`;
    const sourceDID = `did:walmerklx:${sourceSwarmId}:${sourceSubId}`;
    const destDID = `did:walmerklx:${destSwarmId}:${destSubId}`;

    const requestPayload = {
      request_id: requestId,
      source_agent: sourceDID,
      destination_agent: destDID,
      action: action,
      resource: resource,
      payload: payloadText,
      tool: toolName,
      timestamp: Date.now() / 1000,
      agent_id: sourceDID,
      source_type: 'AGENT_MESSAGE',
    };

    const res = await apiClient.interceptRequest(requestPayload);
    setLoading(false);

    if (res.success && res.data) {
      setDecision(res.data);
    } else {
      setErrorResponse(res.error || 'Connection denied by Walmerklx Zero-Trust Mesh');
      if (res.data) {
        setDecision(res.data as InterceptDecision);
      }
    }
  };

  return (
    <div style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '20px', height: 'calc(100vh - 68px)', overflowY: 'auto', boxSizing: 'border-box' }}>
      {/* Scrolltelling Narrative HUD */}
      <ScrollStoryHUD chapters={CONNECTION_STORY_CHAPTERS} />

      {/* Intro Banner */}
      <div className="cyber-card story-card-narrative" style={{ padding: '18px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '6px' }}>
          <Radio size={20} color="var(--cyan-primary)" />
          <h2 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
            ZERO-TRUST INTER-AGENT CONNECTION AUTHORIZER
          </h2>
        </div>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
          Configure a cryptographic inter-agent communication channel. Requests are sent through the authoritative Walmerklx Sidecar Proxy (Port 8002) for real 12-stage validation (mTLS identity, DIFC Rego policy, SIEM drift, Bayesian trust, and Merkle DAG sealing).
        </p>
      </div>

      {/* Chapter 1: Source Caller Configuration */}
      <section id="connection-source" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 01 // SOURCE CALLER IDENTITY & ATTESTATION
        </div>
        <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
            <Layers size={16} color="var(--cyan-primary)" />
            <h3 style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--cyan-primary)', fontFamily: 'var(--font-mono)' }}>
              1. SOURCE CALLER AGENT IDENTITY
            </h3>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '16px' }} aria-busy={agents.length === 0}>
            <div>
              <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '4px', display: 'block' }}>
                Source Swarm
              </label>
              {agents.length === 0 ? (
                <Skeleton variant="rounded" width="100%" height={38} />
              ) : (
                <select
                  className="cyber-select"
                  value={sourceSwarmId}
                  onChange={(e) => {
                    setSourceSwarmId(e.target.value);
                    const s = agents.find((a) => a.id === e.target.value);
                    if (s && s.subagents?.length > 0) {
                      setSourceSubId(s.subagents[0].id);
                    }
                  }}
                >
                  {agents.map((a) => (
                    <option key={a.id} value={a.id}>
                      {a.name} ({a.id})
                    </option>
                  ))}
                </select>
              )}
            </div>

            <div>
              <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '4px', display: 'block' }}>
                Source Subagent
              </label>
              {agents.length === 0 ? (
                <Skeleton variant="rounded" width="100%" height={38} />
              ) : (
                <select
                  className="cyber-select"
                  value={sourceSubId}
                  onChange={(e) => setSourceSubId(e.target.value)}
                >
                  {(sourceSwarm?.subagents || []).map((sub) => (
                    <option key={sub.id} value={sub.id}>
                      {sub.name} ({sub.id})
                    </option>
                  ))}
                </select>
              )}
            </div>
          </div>

          <div className="code-box break-token" style={{ fontSize: '0.75rem', marginTop: '12px' }} title={`did:walmerklx:${sourceSwarmId}:${sourceSubId}`}>
            DID: did:walmerklx:{sourceSwarmId}:{sourceSubId}
          </div>
        </div>
      </section>

      {/* Chapter 2: Destination Configuration */}
      <section id="connection-target" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 02 // DESTINATION TARGET AGENT / TOOL ENDPOINT
        </div>
        <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
            <ArrowRight size={16} color="var(--cyan-primary)" />
            <h3 style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--cyan-primary)', fontFamily: 'var(--font-mono)' }}>
              2. DESTINATION TARGET AGENT / TOOL
            </h3>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '16px' }} aria-busy={agents.length === 0}>
            <div>
              <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '4px', display: 'block' }}>
                Destination Swarm
              </label>
              {agents.length === 0 ? (
                <Skeleton variant="rounded" width="100%" height={38} />
              ) : (
                <select
                  className="cyber-select"
                  value={destSwarmId}
                  onChange={(e) => {
                    setDestSwarmId(e.target.value);
                    const s = agents.find((a) => a.id === e.target.value);
                    if (s && s.subagents?.length > 0) {
                      setDestSubId(s.subagents[0].id);
                    }
                  }}
                >
                  {agents.map((a) => (
                    <option key={a.id} value={a.id}>
                      {a.name} ({a.id})
                    </option>
                  ))}
                </select>
              )}
            </div>

            <div>
              <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '4px', display: 'block' }}>
                Destination Subagent
              </label>
              {agents.length === 0 ? (
                <Skeleton variant="rounded" width="100%" height={38} />
              ) : (
                <select
                  className="cyber-select"
                  value={destSubId}
                  onChange={(e) => setDestSubId(e.target.value)}
                >
                  {(destSwarm?.subagents || []).map((sub) => (
                    <option key={sub.id} value={sub.id}>
                      {sub.name} ({sub.id})
                    </option>
                  ))}
                </select>
              )}
            </div>
          </div>

          <div className="code-box break-token" style={{ fontSize: '0.75rem', marginTop: '12px' }} title={`did:walmerklx:${destSwarmId}:${destSubId}`}>
            DID: did:walmerklx:{destSwarmId}:{destSubId}
          </div>
        </div>
      </section>

      {/* Chapter 3: Protocol, Action, and Payload Parameters */}
      <section id="connection-difc" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 03 // TRANSMISSION PARAMETERS & DIFC TAGS
        </div>
        <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
          <h3 style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)', marginBottom: '14px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Lock size={16} color="var(--cyan-primary)" />
            <span>3. TRANSMISSION PARAMETERS & DIFC TAGS</span>
          </h3>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '14px', marginBottom: '14px' }}>
            <div>
              <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '4px', display: 'block' }}>
                Requested Action
              </label>
              <select
                className="cyber-select"
                value={action}
                onChange={(e) => setAction(e.target.value)}
              >
                <option value="read">read — Read data</option>
                <option value="execute">execute — Execute operation</option>
                <option value="chat_completion">chat_completion — LLM inference</option>
                <option value="write">write — Modify resource</option>
              </select>
            </div>

            <div>
              <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '4px', display: 'block' }}>
                Target Resource
              </label>
              <input
                type="text"
                className="cyber-input"
                value={resource}
                onChange={(e) => setResource(e.target.value)}
                placeholder="e.g. financial_db"
              />
            </div>

            <div>
              <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '4px', display: 'block' }}>
                DIFC Registered Tool
              </label>
              <select
                className="cyber-select"
                value={toolName}
                onChange={(e) => setToolName(e.target.value)}
              >
                <option value="database_read">database_read (MEDIUM integrity / CONFIDENTIAL)</option>
                <option value="shell_exec">shell_exec (HIGH integrity / SECRET)</option>
                <option value="wire_api">wire_api (HIGH integrity / SECRET)</option>
                <option value="llm_model">llm_model (MEDIUM integrity / CONFIDENTIAL)</option>
              </select>
            </div>
          </div>

          <div style={{ marginBottom: '16px' }}>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '4px', display: 'block' }}>
              Payload String / Prompt Content
            </label>
            <textarea
              className="cyber-input"
              rows={3}
              value={payloadText}
              onChange={(e) => setPayloadText(e.target.value)}
              style={{ resize: 'vertical' }}
            />
          </div>

          <button
            className="btn-cyber-primary"
            onClick={handleRequestConnection}
            disabled={loading}
            style={{ width: '100%', justifyContent: 'center', padding: '12px' }}
          >
            <Send size={16} />
            <span>{loading ? 'Submitting to Zero-Trust Interceptor...' : 'Request Authorized Connection via Mesh'}</span>
          </button>
        </div>
      </section>

      {/* Chapter 4: Actual Authoritative Verification Results */}
      <section id="connection-decision" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 04 // ZERO-TRUST GATEWAY DECISION & MERKLE DAG SEAL
        </div>
        {(decision || errorResponse) ? (
          <div className="cyber-card story-card-narrative" style={{
            padding: '20px',
            borderColor: decision?.status === 'ALLOW' ? 'var(--emerald-border)' : 'var(--rose-border)',
            backgroundColor: decision?.status === 'ALLOW' ? 'var(--glass-status-op-bg)' : 'var(--glass-status-err-bg)',
          }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                {decision?.status === 'ALLOW' ? (
                  <ShieldCheck size={24} color="var(--emerald-success)" />
                ) : (
                  <ShieldAlert size={24} color="var(--rose-danger)" />
                )}
                <div>
                  <h3 style={{
                    fontSize: '1rem',
                    fontWeight: 700,
                    color: decision?.status === 'ALLOW' ? 'var(--emerald-success)' : 'var(--rose-danger)',
                    fontFamily: 'var(--font-mono)',
                  }}>
                    AUTHORITATIVE DECISION: {decision?.status || 'DENY'}
                  </h3>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                    Cryptographically sealed in SQLite Merkle DAG audit ledger
                  </p>
                </div>
              </div>

              <span className={`badge-status ${decision?.status === 'ALLOW' ? 'badge-operational' : 'badge-danger'}`}>
                RISK: {decision?.risk_level || 'CRITICAL'}
              </span>
            </div>

            {errorResponse && (
              <div style={{
                padding: '10px 14px',
                backgroundColor: 'var(--glass-status-err-bg)',
                border: '1px solid var(--rose-border)',
                borderRadius: '6px',
                color: 'var(--rose-danger)',
                fontSize: '0.8rem',
                fontFamily: 'var(--font-mono)',
                marginBottom: '14px',
              }}>
                Denial Reason: {errorResponse}
              </div>
            )}

            {loading ? (
              <div
                className="glass-secondary"
                style={{
                  display: 'grid',
                  gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))',
                  gap: '12px',
                  padding: '14px',
                  borderRadius: 'var(--radius-md)',
                  marginBottom: '14px',
                }}
                aria-busy="true"
              >
                {Array.from({ length: 4 }).map((_, idx) => (
                  <div key={idx}>
                    <Skeleton variant="text" width="55%" height="0.65rem" style={{ marginBottom: '6px' }} />
                    <Skeleton variant="text" width="75%" height="1.1rem" />
                  </div>
                ))}
              </div>
            ) : decision && (
              <div
                className="glass-secondary"
                style={{
                  display: 'grid',
                  gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))',
                  gap: '12px',
                  padding: '14px',
                  borderRadius: 'var(--radius-md)',
                  fontFamily: 'var(--font-mono)',
                  fontSize: '0.75rem',
                  marginBottom: '14px',
                }}
              >
                <div>
                  <div style={{ color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <Cpu size={12} color="var(--text-muted)" />
                    <span>DECISION ID</span>
                  </div>
                  <div style={{ color: 'var(--text-main)', fontWeight: 600, marginTop: '2px' }} className="truncate" title={decision.decision_id}>
                    {decision.decision_id || 'N/A'}
                  </div>
                </div>
                <div>
                  <div style={{ color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <Clock size={12} color="var(--cyan-primary)" />
                    <span>LATENCY</span>
                  </div>
                  <div style={{ color: 'var(--cyan-primary)', fontWeight: 600, marginTop: '2px' }}>
                    {decision.latency_ms ? `${decision.latency_ms.toFixed(2)} ms` : '< 2 ms'}
                  </div>
                </div>
                <div>
                  <div style={{ color: 'var(--text-muted)' }}>ENTROPY / DRIFT</div>
                  <div style={{ color: 'var(--text-main)', fontWeight: 600, marginTop: '2px' }}>
                    {(decision.entropy ?? 0).toFixed(2)} / {(decision.drift ?? 0).toFixed(2)}
                  </div>
                </div>
                <div>
                  <div style={{ color: 'var(--text-muted)' }}>BAYESIAN TRUST</div>
                  <div style={{ color: 'var(--emerald-success)', fontWeight: 600, marginTop: '2px' }}>
                    {(decision.trust ?? 0.95).toFixed(2)}
                  </div>
                </div>
              </div>
            )}

            {decision?.decision_node && (
              <div className="code-box" style={{ fontSize: '0.75rem' }}>
                {`// SHA3-256 Merkle DAG Inclusion Node
Decision Node Hash: "${decision.decision_node}"
Provenance Tag: "${decision.prov_id || 'prov_verified'}"
OPA Policy Status: ${decision.opa_allow ? 'PERMITTED' : 'BLOCKED'}
SOAR Action: ${decision.soar ? JSON.stringify(decision.soar) : 'ALLOW_TRAFFIC'}`}
              </div>
            )}
          </div>
        ) : (
          <div className="cyber-card" style={{ padding: '24px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.8rem', fontFamily: 'var(--font-mono)' }}>
            CONFIGURE TRANSMISSION PARAMETERS IN CHAPTER 03 AND CLICK "REQUEST AUTHORIZED CONNECTION" TO EXECUTE INTERCEPTION
          </div>
        )}
      </section>
    </div>
  );
};
