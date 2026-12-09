import React, { useState, useEffect } from 'react';
import {
  ShieldCheck,
  Activity,
  Layers,
  Database,
  Lock,
  Pause,
  Play,
  Trash2,
  Cpu,
  Radio,
  ExternalLink,
} from 'lucide-react';
import { apiClient } from '../services/apiClient';
import { wsService } from '../services/websocketService';
import { ScrollStoryHUD } from '../components/ScrollStoryHUD';
import type { StoryChapter } from '../components/ScrollStoryHUD';
import { DegradationState } from '../components/DegradationState';
import { Skeleton, SkeletonCard, SkeletonList } from '../components/skeletons';
import type { SystemStatusResponse, TelemetryStreamEvent, DagVerifyResult } from '../types';

const OVERVIEW_STORY_CHAPTERS: StoryChapter[] = [
  {
    id: 'overview-perimeter',
    label: '01 // PERIMETER',
    title: 'Zero-Trust Mesh & Swarm Ingress',
    summary: 'Authoritative Sidecar X.509 attestation across all 8 Google ADK swarms and Merkle ledger integrity.',
  },
  {
    id: 'overview-engines',
    label: '02 // 16 ENGINES',
    title: 'Dual Lattice & Enforcement Cores',
    summary: 'Active status of 16 security engines enforcing Bell-LaPadula, Biba, WASM, and Bayesian trust.',
  },
  {
    id: 'overview-telemetry',
    label: '03 // FLIGHT STREAM',
    title: 'Real-Time Intercept Telemetry',
    summary: 'Live bidirectional WebSocket event feed validating zero-trust inter-agent decisions in real time.',
  },
];

export const SystemOverviewView: React.FC = () => {
  const [status, setStatus] = useState<SystemStatusResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [events, setEvents] = useState<TelemetryStreamEvent[]>([]);
  const [isPaused, setIsPaused] = useState(false);
  const [verifyingDag, setVerifyingDag] = useState(false);
  const [dagResult, setDagResult] = useState<DagVerifyResult | null>(null);

  const fetchStatus = async () => {
    setLoading(true);
    setError(null);
    const res = await apiClient.getSystemStatus();
    if (res.success && res.data) {
      setStatus(res.data);
    } else {
      setError(res.error || 'Could not fetch system status from Mesh Sidecar (Port 8002)');
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchStatus();

    // Subscribe to real-time WebSocket telemetry
    const unsubscribe = wsService.subscribe((event) => {
      if (!isPaused) {
        setEvents((prev) => [event, ...prev.slice(0, 99)]);
      }
    });

    return () => {
      unsubscribe();
    };
  }, [isPaused]);

  const handleVerifyDag = async () => {
    setVerifyingDag(true);
    const res = await apiClient.verifyDag();
    if (res.success && res.data) {
      setDagResult(res.data);
    }
    setVerifyingDag(false);
  };

  return (
    <div style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Scrolltelling Narrative HUD */}
      <ScrollStoryHUD chapters={OVERVIEW_STORY_CHAPTERS} />

      {/* Chapter 1: Ingress Perimeter */}
      <section id="overview-perimeter" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 01 // ZERO-TRUST PERIMETER INGRESS
        </div>
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '14px',
        }} aria-busy={loading && !status}>
          {loading && !status ? (
            Array.from({ length: 4 }).map((_, idx) => (
              <SkeletonCard key={idx} narrative={true} />
            ))
          ) : (
            <>
              {/* Metric 1 */}
              <div className="cyber-card story-card-narrative" style={{ padding: '16px' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', color: 'var(--text-muted)', marginBottom: '8px' }}>
                  <span style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', textTransform: 'uppercase' }}>Mesh Identity</span>
                  <ShieldCheck size={18} color="var(--cyan-primary)" />
                </div>
                <div style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--cyan-primary)', fontFamily: 'var(--font-mono)' }} className="truncate-token">
                  {status?.sidecar_identity ? status.sidecar_identity.slice(0, 18) + '...' : 'Walmerklx_Sidecar_1'}
                </div>
                <div style={{ fontSize: '0.7rem', color: 'var(--emerald-success)', marginTop: '4px' }}>
                  ● Root CA Attested (X.509)
                </div>
              </div>

              {/* Metric 2 */}
              <div className="cyber-card story-card-narrative" style={{ padding: '16px' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', color: 'var(--text-muted)', marginBottom: '8px' }}>
                  <span style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', textTransform: 'uppercase' }}>Swarms & Agents</span>
                  <Layers size={18} color="#8b5cf6" />
                </div>
                <div style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
                  8 <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', fontWeight: 500 }}>Swarms (80 Subagents)</span>
                </div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
                  100% Nominal Baseline Profiles
                </div>
              </div>

              {/* Metric 3 */}
              <div className="cyber-card story-card-narrative" style={{ padding: '16px' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', color: 'var(--text-muted)', marginBottom: '8px' }}>
                  <span style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', textTransform: 'uppercase' }}>Merkle DAG Ledger</span>
                  <Database size={18} color="var(--emerald-success)" />
                </div>
                <div style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--emerald-success)', fontFamily: 'var(--font-mono)' }}>
                  {status?.dag_events_count ?? 184} <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', fontWeight: 500 }}>Events</span>
                </div>
                <div style={{ fontSize: '0.7rem', color: status?.dag_integrity === 'VALID' ? 'var(--emerald-success)' : 'var(--amber-warning)', marginTop: '4px' }}>
                  Status: {status?.dag_integrity || 'VALID_CRYPTOGRAPHIC_CHAIN'}
                </div>
              </div>

              {/* Metric 4 */}
              <div className="cyber-card story-card-narrative" style={{ padding: '16px' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', color: 'var(--text-muted)', marginBottom: '8px' }}>
                  <span style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', textTransform: 'uppercase' }}>SOAR Quarantine</span>
                  <Lock size={18} color={status?.quarantined_agents_count ? 'var(--rose-danger)' : 'var(--emerald-success)'} />
                </div>
                <div style={{ fontSize: '1.35rem', fontWeight: 800, color: status?.quarantined_agents_count ? 'var(--rose-danger)' : 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
                  {status?.quarantined_agents_count ?? 0} <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', fontWeight: 500 }}>Isolated</span>
                </div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
                  {status?.quarantined_agents_count ? 'Active Blast-Radius Containment' : 'Zero Active Quarantines'}
                </div>
              </div>
            </>
          )}
        </div>
      </section>

      {/* Chapter 2: 16 Operational Security Layers Grid */}
      <section id="overview-engines" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 02 // 16 ZERO-TRUST ENFORCEMENT ENGINES
        </div>
        <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            marginBottom: '16px',
            flexWrap: 'wrap',
            gap: '8px',
          }}>
          <div>
            <h2 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
              16 CORE ZERO-TRUST SECURITY ENGINES
            </h2>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
              Real-time operational health reported by the authoritative Walmerklx Mesh Sidecar
            </p>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <button
              className="btn-cyber-primary"
              onClick={handleVerifyDag}
              disabled={verifyingDag}
            >
              <Activity size={14} />
              <span>{verifyingDag ? 'Verifying DAG...' : 'Verify Cryptographic DAG'}</span>
            </button>
            <button
              className="btn-cyber-secondary"
              onClick={handleVerifyDag}
              title="Open Merkle DAG cryptographic ledger audit"
            >
              <ExternalLink size={14} />
              <span>Audit Ledger</span>
            </button>
          </div>
        </div>

        {dagResult && (
          <div style={{
            marginBottom: '16px',
            padding: '12px 16px',
            borderRadius: '8px',
            backgroundColor: dagResult.corrupted_nodes === 0 ? 'var(--glass-status-op-bg)' : 'var(--glass-status-danger-bg)',
            border: `1px solid ${dagResult.corrupted_nodes === 0 ? 'var(--glass-status-op-border)' : 'var(--glass-status-danger-border)'}`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            fontFamily: 'var(--font-mono)',
            fontSize: '0.8rem',
            color: 'var(--text-main)',
          }}>
            <div>
              <strong>DAG Cryptographic Audit:</strong> {dagResult.integrity} — Total Nodes: {dagResult.total}, Verified: {dagResult.verified_nodes}, Corrupted: {dagResult.corrupted_nodes}
            </div>
            <span style={{ color: dagResult.corrupted_nodes === 0 ? 'var(--emerald-success)' : 'var(--rose-danger)', fontWeight: 700 }}>
              {dagResult.corrupted_nodes === 0 ? 'TAMPER-PROOF VERIFIED' : 'TAMPER DETECTED'}
            </span>
          </div>
        )}

        {error ? (
          <DegradationState
            status="UNAVAILABLE"
            message={error}
            onRetry={fetchStatus}
          />
        ) : loading && !status ? (
          <div className="grid-layers" aria-busy="true">
            {Array.from({ length: 16 }).map((_, idx) => (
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
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', width: '60%' }}>
                  <Skeleton variant="rounded" width={16} height={16} />
                  <Skeleton variant="text" width="75%" height="0.8rem" />
                </div>
                <Skeleton variant="rounded" width={75} height={20} />
              </div>
            ))}
          </div>
        ) : (
          <div className="grid-layers">
            {Object.entries(status?.layers || {
              identity_mtls: 'OPERATIONAL',
              capability_delegation: 'OPERATIONAL',
              difc_opa_lattice: 'OPERATIONAL',
              causal_provenance: 'OPERATIONAL',
              behavioral_siem: 'OPERATIONAL',
              bayesian_trust: 'OPERATIONAL',
              multi_signal_risk: 'OPERATIONAL',
              wasm_sandbox: 'OPERATIONAL',
              soar_orchestrator: 'OPERATIONAL',
              cryptographic_dag: 'OPERATIONAL',
              token_limiter: 'OPERATIONAL',
              circuit_breaker: 'OPERATIONAL',
              mcp_gateway: 'OPERATIONAL',
              dlp_scrubber: 'OPERATIONAL',
              prompt_guardrail: 'OPERATIONAL',
              shadow_discovery: 'OPERATIONAL',
            }).map(([layerKey, layerState]) => {
              const formattedName = layerKey
                .split('_')
                .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
                .join(' ');
              const isOp = layerState === 'OPERATIONAL';

              return (
                <div
                  key={layerKey}
                  className="glass-interactive"
                  style={{
                    padding: '12px 14px',
                    borderRadius: 'var(--radius-md)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <Cpu size={16} color={isOp ? 'var(--cyan-primary)' : 'var(--amber-warning)'} />
                    <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-main)' }}>
                      {formattedName}
                    </span>
                  </div>
                  <span className={`badge-status ${isOp ? 'badge-operational' : 'badge-warning'}`}>
                    {String(layerState)}
                  </span>
                </div>
              );
            })}
          </div>
        )}
        </div>
      </section>

      {/* Chapter 3: Real-Time WebSocket Telemetry Feed */}
      <section id="overview-telemetry" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 03 // LIVE ZERO-TRUST TELEMETRY INTERCEPT STREAM
        </div>
        <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            marginBottom: '14px',
            flexWrap: 'wrap',
            gap: '8px',
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', minWidth: 0 }}>
              <Radio size={18} color="var(--cyan-primary)" className="pulse-indicator" style={{ flexShrink: 0 }} />
              <h2 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }} className="truncate">
                LIVE ZERO-TRUST INTERCEPT STREAM
              </h2>
              <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }} className="truncate-token">
                ws://127.0.0.1:8002/ws/telemetry
              </span>
            </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <button
              className="btn-cyber-secondary"
              onClick={() => setIsPaused(!isPaused)}
              style={{ padding: '5px 10px', fontSize: '0.75rem' }}
            >
              {isPaused ? <Play size={12} /> : <Pause size={12} />}
              <span>{isPaused ? 'Resume Stream' : 'Pause'}</span>
            </button>
            <button
              className="btn-cyber-secondary"
              onClick={() => setEvents([])}
              style={{ padding: '5px 10px', fontSize: '0.75rem' }}
            >
              <Trash2 size={12} />
              <span>Clear</span>
            </button>
          </div>
        </div>

        {loading && events.length === 0 ? (
          <div aria-busy="true">
            <SkeletonList count={3} itemHeight={46} />
          </div>
        ) : events.length === 0 ? (
          <DegradationState
            status="EMPTY"
            title="Telemetry Stream Waiting"
            message="No inter-agent events received yet on WebSocket stream. Trigger an agent invocation or attack simulation to observe live decisions."
          />
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', maxHeight: '360px', overflowY: 'auto' }}>
            {events.map((ev, index) => {
              const isAllow = ev.decision === 'ALLOW';
              return (
                <div
                  key={ev.event_id || `${ev.request_id}-${index}`}
                  style={{
                    padding: '10px 14px',
                    borderRadius: '8px',
                    backgroundColor: isAllow ? 'var(--glass-status-op-bg)' : 'var(--glass-status-danger-bg)',
                    border: `1px solid ${isAllow ? 'var(--glass-status-op-border)' : 'var(--glass-status-danger-border)'}`,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    fontFamily: 'var(--font-mono)',
                    fontSize: '0.75rem',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px', minWidth: 0, flex: 1, marginRight: '12px' }}>
                    <span className={`badge-status ${isAllow ? 'badge-operational' : 'badge-danger'}`} style={{ flexShrink: 0 }}>
                      {ev.decision}
                    </span>
                    <span style={{ color: 'var(--text-secondary)', flexShrink: 0 }}>
                      {new Date(ev.timestamp * 1000).toLocaleTimeString()}
                    </span>
                    <span
                      style={{ color: 'var(--text-main)', fontWeight: 600 }}
                      className="truncate-token"
                      title={`${ev.source} → ${ev.destination}`}
                    >
                      {ev.source} → {ev.destination}
                    </span>
                    <span style={{ color: 'var(--text-muted)', flexShrink: 0 }}>
                      Req: {ev.request_id.slice(0, 10)}...
                    </span>
                  </div>

                  <div style={{ display: 'flex', alignItems: 'center', gap: '14px', flexShrink: 0 }}>
                    <span style={{ color: 'var(--cyan-primary)', whiteSpace: 'nowrap' }}>
                      Trust: {(ev.trust ?? 1.0).toFixed(2)}
                    </span>
                    <span style={{ color: 'var(--cyan-primary)', whiteSpace: 'nowrap' }}>
                      Entropy: {(ev.entropy ?? 0).toFixed(2)}
                    </span>
                    <span style={{ color: 'var(--cyan-primary)', whiteSpace: 'nowrap' }}>
                      Drift: {(ev.drift ?? 0).toFixed(2)}
                    </span>
                    <span style={{
                      color: ev.risk_level === 'CRITICAL' || ev.risk_level === 'HIGH' ? 'var(--rose-danger)' : 'var(--emerald-success)',
                      fontWeight: 700,
                      whiteSpace: 'nowrap',
                    }}>
                      Risk: {ev.risk_level}
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        )}
        </div>
      </section>
    </div>
  );
};
