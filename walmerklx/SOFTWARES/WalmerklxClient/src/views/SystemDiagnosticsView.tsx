import React, { useState, useEffect } from 'react';
import {
  Activity,
  ShieldAlert,
  Zap,
  Play,
  CheckCircle,
  AlertOctagon,
  RotateCcw,
  Trash2,
  Lock,
} from 'lucide-react';
import { apiClient } from '../services/apiClient';
import type { AttackDefinition, CircuitBreakerState, ShadowAgentItem } from '../types';
import { DegradationState } from '../components/DegradationState';
import { Skeleton } from '../components/skeletons';
import { ScrollStoryHUD } from '../components/ScrollStoryHUD';
import type { StoryChapter } from '../components/ScrollStoryHUD';

const DIAGNOSTICS_STORY_CHAPTERS: StoryChapter[] = [
  {
    id: 'diag-ambient',
    label: '01 // AMBIENT TRAPS',
    title: 'Shadow Agent Ambient Authority Traps',
    summary: 'Discovery honeytokens catching unauthorized rogue callers lacking X.509 DIDs.',
  },
  {
    id: 'diag-breakers',
    label: '02 // CIRCUIT BREAKERS',
    title: 'Inter-Agent Failure Isolation Locks',
    summary: 'Cascade isolation tripwires preventing runaway error and prompt storm loops.',
  },
  {
    id: 'diag-adversarial',
    label: '03 // 30-ATTACK SUITE',
    title: 'Red vs Blue Adversarial Benchmark Suite',
    summary: 'MITRE ATLAS / OWASP attack penetration suite with live Zero-Trust containment.',
  },
];

export const SystemDiagnosticsView: React.FC = () => {
  const [attacks, setAttacks] = useState<AttackDefinition[]>([]);
  const [circuits, setCircuits] = useState<Record<string, CircuitBreakerState>>({});
  const [shadowAgents, setShadowAgents] = useState<ShadowAgentItem[]>([]);
  const [loading, setLoading] = useState(true);

  // Simulation state
  const [selectedAttackId, setSelectedAttackId] = useState<string>('ATK-001');
  const [posture, setPosture] = useState<'lockdown' | 'deweaponize' | 'surveillance'>('lockdown');
  const [simulating, setSimulating] = useState(false);
  const [simResult, setSimResult] = useState<Record<string, unknown> | null>(null);

  const fetchDiagnostics = async () => {
    setLoading(true);
    const [atkRes, circRes, shadowRes] = await Promise.all([
      apiClient.getAttacks(),
      apiClient.getCircuitBreakers(),
      apiClient.getShadowAgents(),
    ]);

    if (atkRes.success && atkRes.data?.attacks) {
      setAttacks(atkRes.data.attacks);
      if (atkRes.data.attacks.length > 0 && !selectedAttackId) {
        setSelectedAttackId(atkRes.data.attacks[0].attack_id);
      }
    }
    if (circRes.success && circRes.data?.circuits) {
      setCircuits(circRes.data.circuits);
    }
    if (shadowRes.success && shadowRes.data) {
      setShadowAgents(shadowRes.data);
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchDiagnostics();
  }, []);

  const handleSimulate = async () => {
    setSimulating(true);
    setSimResult(null);
    const res = await apiClient.simulateAttack({
      attack_id: selectedAttackId,
      posture,
      domain: 'financial',
    });
    setSimulating(false);
    if (res.success && res.data) {
      setSimResult(res.data as Record<string, unknown>);
    } else {
      setSimResult({ status: 'SIMULATION_ERROR', error: res.error });
    }
  };

  const handleClearShadowAgents = async () => {
    await apiClient.clearShadowAgents();
    fetchDiagnostics();
  };

  const handleResetCircuit = async (circuitKey: string) => {
    await apiClient.resetCircuitBreaker(circuitKey);
    fetchDiagnostics();
  };

  const currentAttack = attacks.find((a) => a.attack_id === selectedAttackId) || attacks[0];

  return (
    <div style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '20px', height: 'calc(100vh - 68px)', overflowY: 'auto', boxSizing: 'border-box' }}>
      {/* Scrolltelling Narrative HUD */}
      <ScrollStoryHUD chapters={DIAGNOSTICS_STORY_CHAPTERS} />

      {/* Diagnostics Overview Banner */}
      <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px' }}>
          <Activity size={22} color="var(--cyan-primary)" />
          <h2 style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
            SYSTEM DIAGNOSTICS & THREAT CONTAINMENT MONITOR
          </h2>
        </div>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
          Real-time diagnostics tracking rogue shadow agent ambient discovery traps, circuit breaker trip states, and automated execution of the 30-attack adversarial benchmark suite.
        </p>

        {loading && (
          <div style={{
            marginTop: '12px',
            padding: '8px 14px',
            backgroundColor: 'var(--glass-status-info-bg)',
            border: '1px solid var(--glass-status-info-border)',
            borderRadius: '6px',
            color: 'var(--cyan-primary)',
            fontFamily: 'var(--font-mono)',
            fontSize: '0.75rem',
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
          }}>
            <Activity size={14} />
            <span>Polling real-time telemetry, circuit states, and adversary definitions...</span>
          </div>
        )}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: '20px' }}>
        {/* Chapter 1: Shadow Agent Trap Card */}
        <section id="diag-ambient" className="scrollstory-section">
          <div className="story-step-badge">
            CHAPTER 01 // SHADOW AGENT AMBIENT AUTHORITY TRAP
          </div>
          <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <ShieldAlert size={18} color={shadowAgents.length > 0 ? 'var(--rose-danger)' : 'var(--emerald-success)'} />
                <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
                  SHADOW AGENT AMBIENT AUTHORITY TRAP
                </h3>
              </div>
              {shadowAgents.length > 0 && (
                <button
                  className="btn-cyber-secondary"
                  onClick={handleClearShadowAgents}
                  style={{ padding: '4px 10px', fontSize: '0.75rem' }}
                >
                  <Trash2 size={12} />
                  <span>Clear Traps</span>
                </button>
              )}
            </div>

            {shadowAgents.length === 0 ? (
              <div style={{
                padding: '24px',
                textAlign: 'center',
                backgroundColor: 'var(--glass-status-op-bg)',
                border: '1px solid var(--glass-status-op-border)',
                borderRadius: '8px',
              }}>
                <CheckCircle size={28} color="var(--emerald-success)" style={{ margin: '0 auto 8px' }} />
                <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--emerald-success)', fontFamily: 'var(--font-mono)' }}>
                  ZERO SHADOW AGENTS DETECTED
                </div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
                  All callers adhere strictly to X.509 certificate and SPIFFE DID attestation.
                </div>
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', maxHeight: '200px', overflowY: 'auto' }}>
                {shadowAgents.map((s, idx) => (
                  <div
                    key={idx}
                    style={{
                      padding: '10px 12px',
                      borderRadius: '6px',
                      backgroundColor: 'var(--glass-status-danger-bg)',
                      border: '1px solid var(--glass-status-danger-border)',
                      fontFamily: 'var(--font-mono)',
                      fontSize: '0.75rem',
                    }}
                  >
                    <div style={{ color: 'var(--rose-danger)', fontWeight: 700 }} className="truncate-token" title={`TRAPPED: ${s.agent_id}`}>
                      TRAPPED: {s.agent_id}
                    </div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: '0.7rem', marginTop: '2px' }} className="truncate" title={`Resource: ${s.resource} — Reason: ${s.reason}`}>
                      Resource: {s.resource} — Reason: {s.reason}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </section>

        {/* Chapter 2: Circuit Breakers Card */}
        <section id="diag-breakers" className="scrollstory-section">
          <div className="story-step-badge">
            CHAPTER 02 // INTER-AGENT CIRCUIT BREAKERS & TRIP LOCKS
          </div>
          <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
              <Zap size={18} color="var(--amber-warning)" />
              <Lock size={16} color="var(--cyan-primary)" />
              <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
                INTER-AGENT CIRCUIT BREAKERS & TRIP LOCKS
              </h3>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', maxHeight: '200px', overflowY: 'auto' }}>
              {loading && Object.keys(circuits).length === 0 ? (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }} aria-busy="true">
                  {Array.from({ length: 3 }).map((_, idx) => (
                    <div
                      key={idx}
                      style={{
                        padding: '10px 12px',
                        borderRadius: '6px',
                        backgroundColor: 'var(--color-secondary-bg)',
                        border: '1px solid var(--skeleton-border)',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                        height: '42px',
                        boxSizing: 'border-box',
                      }}
                    >
                      <Skeleton variant="text" width="60%" height="0.8rem" />
                      <Skeleton variant="rounded" width={65} height={18} />
                    </div>
                  ))}
                </div>
              ) : Object.keys(circuits).length === 0 ? (
                <div style={{
                  padding: '24px',
                  textAlign: 'center',
                  backgroundColor: 'var(--glass-status-op-bg)',
                  border: '1px solid var(--glass-status-op-border)',
                  borderRadius: '8px',
                }}>
                  <CheckCircle size={28} color="var(--emerald-success)" style={{ margin: '0 auto 8px' }} />
                  <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--emerald-success)', fontFamily: 'var(--font-mono)' }}>
                    ALL CIRCUITS CLOSED (NOMINAL)
                  </div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
                    No cascades, runaway retry loops, or error tripwires active.
                  </div>
                </div>
              ) : (
                Object.entries(circuits).map(([circuitKey, state]) => (
                  <div
                    key={circuitKey}
                    style={{
                      padding: '10px 12px',
                      borderRadius: '6px',
                      backgroundColor: state.state === 'CLOSED' ? 'var(--glass-status-op-bg)' : 'var(--glass-status-danger-bg)',
                      border: `1px solid ${state.state === 'CLOSED' ? 'var(--glass-status-op-border)' : 'var(--glass-status-danger-border)'}`,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      fontFamily: 'var(--font-mono)',
                      fontSize: '0.75rem',
                      gap: '8px',
                    }}
                  >
                    <div style={{ minWidth: 0, flex: 1, marginRight: '8px' }}>
                      <span style={{ fontWeight: 700, color: 'var(--text-main)' }} className="truncate-token" title={circuitKey}>{circuitKey}</span>
                      <span style={{ color: 'var(--text-muted)', marginLeft: '8px', whiteSpace: 'nowrap' }}>Failures: {state.failure_count}</span>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexShrink: 0 }}>
                      <span className={`badge-status ${state.state === 'CLOSED' ? 'badge-operational' : 'badge-danger'}`}>
                        {state.state}
                      </span>
                      {state.state !== 'CLOSED' && (
                        <button
                          className="btn-cyber-secondary"
                          onClick={() => handleResetCircuit(circuitKey)}
                          style={{ padding: '2px 6px', fontSize: '0.65rem' }}
                        >
                          <RotateCcw size={10} />
                        </button>
                      )}
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </section>
      </div>

      {/* Chapter 3: 30-Attack Adversarial Benchmark Suite */}
      <section id="diag-adversarial" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 03 // 30-ATTACK ADVERSARIAL PENETRATION BENCHMARK SUITE ({attacks.length} SCENARIOS)
        </div>
        <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                <AlertOctagon size={20} color="var(--rose-danger)" />
                <h3 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
                  30-ATTACK ADVERSARIAL PENETRATION BENCHMARK SUITE ({attacks.length} SCENARIOS)
                </h3>
              </div>
              <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                Aligned with MITRE ATLAS & OWASP Top 10 for LLM/Agentic Systems
              </p>
            </div>
          </div>

          {loading && attacks.length === 0 ? (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '20px' }} aria-busy="true">
              <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                <div>
                  <Skeleton variant="text" width="45%" height="0.75rem" style={{ marginBottom: '6px' }} />
                  <Skeleton variant="rounded" width="100%" height={38} />
                </div>
                <div>
                  <Skeleton variant="text" width="40%" height="0.75rem" style={{ marginBottom: '6px' }} />
                  <Skeleton variant="rounded" width="100%" height={38} />
                </div>
                <div style={{ padding: '14px', background: 'var(--color-secondary-bg)', borderRadius: '8px', border: '1px solid var(--skeleton-border)' }}>
                  <Skeleton variant="text" width="60%" height="0.85rem" style={{ marginBottom: '8px' }} />
                  <Skeleton variant="text" width="90%" height="0.75rem" style={{ marginBottom: '6px' }} />
                  <Skeleton variant="text" width="75%" height="0.75rem" />
                </div>
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                <div style={{ padding: '16px', background: 'var(--color-secondary-bg)', borderRadius: '8px', border: '1px solid var(--skeleton-border)' }}>
                  <Skeleton variant="text" width="50%" height="0.9rem" style={{ marginBottom: '10px' }} />
                  <Skeleton variant="text" width="100%" height="3rem" />
                </div>
              </div>
            </div>
          ) : !loading && attacks.length === 0 ? (
            <DegradationState status="EMPTY" message="No adversarial attacks registered from the backend benchmark suite. Verify mesh connection." />
          ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '20px' }}>
            {/* Attack Selector & Execution Form */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
                  Select Adversarial Attack Scenario
                </label>
                <select
                  className="cyber-select"
                  value={selectedAttackId}
                  onChange={(e) => setSelectedAttackId(e.target.value)}
                >
                  {attacks.map((atk) => (
                    <option key={atk.attack_id} value={atk.attack_id}>
                      [{atk.attack_id}] {atk.name} — ({atk.financial_impact || atk.threat_level})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
                  Mesh Defense Posture Mode
                </label>
                <select
                  className="cyber-select"
                  value={posture}
                  onChange={(e) => setPosture(e.target.value as 'lockdown' | 'deweaponize' | 'surveillance')}
                >
                  <option value="lockdown">LOCKDOWN — Strict Zero-Trust Fail-Closed Block</option>
                  <option value="deweaponize">DEWEAPONIZE — Dynamic Sanitization, Redaction & Sandboxed Execution</option>
                  <option value="surveillance">SURVEILLANCE — Passive Telemetry Logging Mode</option>
                </select>
              </div>

              {currentAttack && (
                <div
                  className="glass-secondary"
                  style={{
                    padding: '12px',
                    borderRadius: 'var(--radius-md)',
                    fontFamily: 'var(--font-mono)',
                    fontSize: '0.725rem',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '4px',
                  }}
                >
                  <div>
                    <span style={{ color: 'var(--text-muted)' }}>THREAT LEVEL:</span>{' '}
                    <span style={{ color: 'var(--rose-danger)', fontWeight: 700 }}>{currentAttack.threat_level || 'CRITICAL'}</span>
                  </div>
                  <div>
                    <span style={{ color: 'var(--text-muted)' }}>EXPECTED DEFENSE:</span>{' '}
                    <span style={{ color: 'var(--cyan-primary)' }}>{currentAttack.expected_mechanism}</span>
                  </div>
                  <div>
                    <span style={{ color: 'var(--text-muted)' }}>POTENTIAL IMPACT:</span>{' '}
                    <span style={{ color: 'var(--amber-warning)' }}>{currentAttack.financial_impact}</span>
                  </div>
                </div>
              )}

              <button
                className="btn-cyber-primary"
                onClick={handleSimulate}
                disabled={simulating}
                style={{ justifyContent: 'center', padding: '10px' }}
              >
                <Play size={14} />
                <span>{simulating ? 'Simulating Attack Vector...' : 'Execute Red vs Blue Penetration Benchmark'}</span>
              </button>
            </div>

            {/* Simulation Results Output */}
            <div
              className="glass-secondary"
              style={{
                padding: '14px',
                borderRadius: 'var(--radius-md)',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
              }}
            >
              <div>
                <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--cyan-primary)', fontFamily: 'var(--font-mono)', marginBottom: '8px' }}>
                  BENCHMARK CONTAINMENT RESULTS
                </div>

                {simResult ? (
                  <div className="code-box" style={{ maxHeight: '200px' }}>
                    {JSON.stringify(simResult, null, 2)}
                  </div>
                ) : (
                  <div style={{ color: 'var(--text-muted)', fontSize: '0.75rem', fontFamily: 'var(--font-mono)', padding: '20px 0', textAlign: 'center' }}>
                    Select an attack and press Execute to test live Zero-Trust mitigation against the mesh.
                  </div>
                )}
              </div>

              <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', marginTop: '8px' }}>
                Results are validated in real time against the SHA3-256 Merkle DAG and logged to the flight recorder.
              </div>
            </div>
          </div>
          )}
        </div>
      </section>
    </div>
  );
};
