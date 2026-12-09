import React, { useState, useEffect } from 'react';
import {
  FileCheck2,
  Shield,
  Layers,
  Terminal,
  Play,
  CheckCircle,
  AlertCircle,
} from 'lucide-react';
import { apiClient } from '../services/apiClient';
import type { ToolSecurityLabel } from '../types';
import { DegradationState } from '../components/DegradationState';
import { Skeleton } from '../components/skeletons';
import { ScrollStoryHUD } from '../components/ScrollStoryHUD';
import type { StoryChapter } from '../components/ScrollStoryHUD';

const POLICIES_STORY_CHAPTERS: StoryChapter[] = [
  {
    id: 'policies-lattice',
    label: '01 // DUAL LATTICE',
    title: 'Bell-LaPadula & Biba Policy Lattice',
    summary: 'Mathematical duality enforcing No Read Up / No Write Down and No Read Down / No Write Up.',
  },
  {
    id: 'policies-matrix',
    label: '02 // DIFC TOOLS',
    title: 'Registered DIFC Tool Security Matrix',
    summary: 'Catalog of 16 tool endpoints, required integrity tiers, and maximum secrecy clearance ceilings.',
  },
  {
    id: 'policies-sandbox',
    label: '03 // REGO SANDBOX',
    title: 'Interactive OPA Rego Evaluator',
    summary: 'Simulate arbitrary agent requests against the live Open Policy Agent engine.',
  },
];

export const SecurityPoliciesView: React.FC = () => {
  const [tools, setTools] = useState<Record<string, ToolSecurityLabel>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Policy Sandbox form state
  const [evalSource, setEvalSource] = useState('did:walmerklx:auditor_agent');
  const [evalDest, setEvalDest] = useState('payment_gateway');
  const [evalAction, setEvalAction] = useState('execute');
  const [evalResource, setEvalResource] = useState('wire_transfer');
  const [evalSecrecy, setEvalSecrecy] = useState('CONFIDENTIAL');
  const [evalIntegrity, setEvalIntegrity] = useState('HIGH');
  const [evalToolIntegrity, setEvalToolIntegrity] = useState('HIGH');
  const [evalToolSecrecy, setEvalToolSecrecy] = useState('CONFIDENTIAL');

  const [evalResult, setEvalResult] = useState<Record<string, unknown> | null>(null);
  const [evaluating, setEvaluating] = useState(false);

  useEffect(() => {
    async function loadToolRegistry() {
      setLoading(true);
      const res = await apiClient.getToolRegistry();
      if (res.success && res.data?.tools) {
        setTools(res.data.tools);
      } else {
        setError(res.error || 'Could not load OPA tool registry from backend.');
      }
      setLoading(false);
    }
    loadToolRegistry();
  }, []);

  const handleEvaluate = async () => {
    setEvaluating(true);
    setEvalResult(null);

    const payload = {
      capability: {
        subject_did: evalSource,
        resource: evalResource,
        action: evalAction,
      },
      request: {
        source_agent: evalSource,
        destination_agent: evalDest,
        action: evalAction,
        resource: evalResource,
      },
      payload_tags: {
        secrecy: evalSecrecy,
        integrity: evalIntegrity,
      },
      tool_labels: {
        required_integrity: evalToolIntegrity,
        max_secrecy_clearance: evalToolSecrecy,
      },
    };

    const res = await apiClient.evaluatePolicy(payload);
    setEvaluating(false);

    if (res.success && res.data) {
      setEvalResult(res.data);
    } else {
      setEvalResult({ allow: false, deny_reasons: [res.error || 'Evaluation failed'] });
    }
  };

  return (
    <div style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '20px', height: 'calc(100vh - 68px)', overflowY: 'auto', boxSizing: 'border-box' }}>
      {/* Scrolltelling Narrative HUD */}
      <ScrollStoryHUD chapters={POLICIES_STORY_CHAPTERS} />

      {/* Chapter 1: Policy Lattice Description */}
      <section id="policies-lattice" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 01 // DUAL LATTICE MATHEMATICAL THEORY
        </div>
        <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px' }}>
            <FileCheck2 size={22} color="var(--cyan-primary)" />
            <Shield size={20} color="var(--emerald-success)" />
            <h2 style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
              OPA REGO DECENTRALIZED INFORMATION FLOW CONTROL (DIFC) LATTICE
            </h2>
          </div>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
            Walmerklx embeds dual-security mathematical lattices: <strong>Bell-LaPadula</strong> confidentiality (No Read Up, No Write Down) combined with <strong>Biba</strong> integrity (No Read Down, No Write Up). Every agent-to-agent message and tool invocation undergoes strict Rego policy evaluation.
          </p>
        </div>
      </section>

      {/* Chapter 2: Registered DIFC Tools Matrix */}
      <section id="policies-matrix" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 02 // REGISTERED DIFC TOOL SECURITY MATRIX ({Object.keys(tools).length})
        </div>
        <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
            <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Layers size={16} color="var(--cyan-primary)" />
              <span>REGISTERED DIFC TOOL SECURITY MATRIX ({Object.keys(tools).length})</span>
            </h3>
            <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
              Mesh/policies/tool_registry.json
            </span>
          </div>

          {error ? (
            <DegradationState status="UNAVAILABLE" message={error} />
          ) : loading && Object.keys(tools).length === 0 ? (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '10px' }} aria-busy="true">
              {Array.from({ length: 6 }).map((_, idx) => (
                <div
                  key={idx}
                  className="glass-secondary"
                  style={{
                    padding: '12px 14px',
                    borderRadius: 'var(--radius-md)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    boxSizing: 'border-box',
                    height: '46px',
                  }}
                >
                  <Skeleton variant="text" width="45%" height="0.85rem" />
                  <div style={{ display: 'flex', gap: '8px' }}>
                    <Skeleton variant="rounded" width={75} height={18} />
                    <Skeleton variant="rounded" width={85} height={18} />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '10px' }}>
              {Object.entries(tools).map(([toolName, labels]) => (
                <div
                  key={toolName}
                  className="glass-interactive"
                  style={{
                    padding: '12px 14px',
                    borderRadius: 'var(--radius-md)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                  }}
                >
                  <div style={{ minWidth: 0, flex: 1, marginRight: '10px' }}>
                    <span
                      style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}
                      className="truncate-token"
                      title={toolName}
                    >
                      {toolName}
                    </span>
                  </div>

                  <div style={{ display: 'flex', gap: '8px', flexShrink: 0 }}>
                    <span style={{
                      fontSize: '0.65rem',
                      fontFamily: 'var(--font-mono)',
                      padding: '2px 8px',
                      borderRadius: '4px',
                      backgroundColor: labels.required_integrity === 'HIGH' ? 'var(--glass-status-op-bg)' : 'var(--glass-secondary)',
                      color: labels.required_integrity === 'HIGH' ? 'var(--emerald-success)' : 'var(--cyan-primary)',
                      border: `1px solid ${labels.required_integrity === 'HIGH' ? 'var(--emerald-border)' : 'var(--cyan-border)'}`,
                      whiteSpace: 'nowrap',
                    }}>
                      Integrity: {labels.required_integrity}
                    </span>

                    <span style={{
                      fontSize: '0.65rem',
                      fontFamily: 'var(--font-mono)',
                      padding: '2px 8px',
                      borderRadius: '4px',
                      backgroundColor: labels.max_secrecy_clearance === 'SECRET' ? 'var(--glass-status-err-bg)' : 'var(--glass-status-warn-bg)',
                      color: labels.max_secrecy_clearance === 'SECRET' ? 'var(--rose-danger)' : 'var(--amber-warning)',
                      border: `1px solid ${labels.max_secrecy_clearance === 'SECRET' ? 'var(--rose-border)' : 'var(--amber-border)'}`,
                      whiteSpace: 'nowrap',
                    }}>
                      Clearance: {labels.max_secrecy_clearance}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      {/* Chapter 3: Live OPA Policy Evaluator Sandbox */}
      <section id="policies-sandbox" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 03 // LIVE OPA POLICY EVALUATOR SANDBOX
        </div>
        <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
            <Terminal size={18} color="var(--cyan-primary)" />
            <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--cyan-primary)', fontFamily: 'var(--font-mono)' }}>
              INTERACTIVE REGO POLICY EVALUATOR
            </h3>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
                  Source Agent DID
                </label>
                <input
                  type="text"
                  className="cyber-input"
                  value={evalSource}
                  onChange={(e) => setEvalSource(e.target.value)}
                />
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
                  Destination Target / Agent
                </label>
                <input
                  type="text"
                  className="cyber-input"
                  value={evalDest}
                  onChange={(e) => setEvalDest(e.target.value)}
                />
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
                  Target Resource
                </label>
                <input
                  type="text"
                  className="cyber-input"
                  value={evalResource}
                  onChange={(e) => setEvalResource(e.target.value)}
                />
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
                  Action
                </label>
                <input
                  type="text"
                  className="cyber-input"
                  value={evalAction}
                  onChange={(e) => setEvalAction(e.target.value)}
                />
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
                  Payload Secrecy
                </label>
                <select
                  className="cyber-select"
                  value={evalSecrecy}
                  onChange={(e) => setEvalSecrecy(e.target.value)}
                >
                  <option value="SECRET">SECRET</option>
                  <option value="CONFIDENTIAL">CONFIDENTIAL</option>
                  <option value="INTERNAL">INTERNAL</option>
                  <option value="PUBLIC">PUBLIC</option>
                </select>
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
                  Payload Integrity
                </label>
                <select
                  className="cyber-select"
                  value={evalIntegrity}
                  onChange={(e) => setEvalIntegrity(e.target.value)}
                >
                  <option value="HIGH">HIGH</option>
                  <option value="MEDIUM">MEDIUM</option>
                  <option value="LOW">LOW</option>
                </select>
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
                  Tool Req. Integrity
                </label>
                <select
                  className="cyber-select"
                  value={evalToolIntegrity}
                  onChange={(e) => setEvalToolIntegrity(e.target.value)}
                >
                  <option value="HIGH">HIGH</option>
                  <option value="MEDIUM">MEDIUM</option>
                  <option value="LOW">LOW</option>
                </select>
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
                  Tool Max Clearance
                </label>
                <select
                  className="cyber-select"
                  value={evalToolSecrecy}
                  onChange={(e) => setEvalToolSecrecy(e.target.value)}
                >
                  <option value="SECRET">SECRET</option>
                  <option value="CONFIDENTIAL">CONFIDENTIAL</option>
                  <option value="INTERNAL">INTERNAL</option>
                </select>
              </div>
            </div>

            <button
              className="btn-cyber-primary"
              onClick={handleEvaluate}
              disabled={evaluating}
              style={{ width: '100%', justifyContent: 'center', marginTop: '6px' }}
            >
              <Play size={14} />
              <span>{evaluating ? 'Evaluating in OPA...' : 'Evaluate Against Rego Lattice'}</span>
            </button>

            {evalResult && (
              <div style={{
                marginTop: '12px',
                padding: '12px',
                borderRadius: '8px',
                backgroundColor: evalResult.allow ? 'var(--glass-status-op-bg)' : 'var(--glass-status-err-bg)',
                border: `1px solid ${evalResult.allow ? 'var(--emerald-border)' : 'var(--rose-border)'}`,
                fontFamily: 'var(--font-mono)',
                fontSize: '0.75rem',
              }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '4px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    {evalResult.allow ? (
                      <CheckCircle size={16} color="var(--emerald-success)" />
                    ) : (
                      <AlertCircle size={16} color="var(--rose-danger)" />
                    )}
                    <span style={{ fontWeight: 700, color: evalResult.allow ? 'var(--emerald-success)' : 'var(--rose-danger)' }}>
                      OPA DECISION: {evalResult.allow ? 'PERMITTED (ALLOW)' : 'DENIED (BLOCK)'}
                    </span>
                  </div>
                </div>
                {Array.isArray(evalResult.deny_reasons) && (evalResult.deny_reasons as string[]).length > 0 && (
                  <div style={{ color: 'var(--rose-danger)', marginTop: '6px' }}>
                    Deny Reasons: {(evalResult.deny_reasons as string[]).join('; ')}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </section>
    </div>
  );
};
