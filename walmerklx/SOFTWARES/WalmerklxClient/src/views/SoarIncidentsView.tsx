import React, { useState, useEffect } from 'react';
import {
  AlertOctagon,
  ShieldAlert,
  Zap,
  CheckCircle,
  RefreshCw,
  Unlock,
  Lock,
  Cpu,
  Clock,
} from 'lucide-react';
import { apiClient } from '../services/apiClient';
import { Skeleton } from '../components/skeletons';
import { ScrollStoryHUD } from '../components/ScrollStoryHUD';
import type { StoryChapter } from '../components/ScrollStoryHUD';

const SOAR_STORY_CHAPTERS: StoryChapter[] = [
  {
    id: 'soar-ladder',
    label: '01 // RESPONSE LADDER',
    title: '5-Tier Self-Healing Escalation Ladder',
    summary: 'Autonomous progressive mitigation escalation from microsecond throttling to hard cryptographic containment.',
  },
  {
    id: 'soar-quarantine',
    label: '02 // QUARANTINE ROSTER',
    title: 'Isolated Agent Workload Registry',
    summary: 'Active containment roster of rogue, high-drift, or non-compliant agent processes with manual release gates.',
  },
  {
    id: 'soar-manual',
    label: '03 // MANUAL REMEDIATION',
    title: 'Administrative Security Overrides',
    summary: 'Authoritative human operator manual containment actions, certificate revocations, and audit triggers.',
  },
];

export const SoarIncidentsView: React.FC = () => {
  const [quarantinedAgents, setQuarantinedAgents] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [actionAgentId, setActionAgentId] = useState('');
  const [actionReason, setActionReason] = useState('High semantic drift and unauthorized tool execution');
  const [submitting, setSubmitting] = useState(false);
  const [notification, setNotification] = useState<{ message: string; type: 'success' | 'error' } | null>(null);

  const fetchSoarState = async () => {
    setLoading(true);
    try {
      const res = await apiClient.getQuarantined();
      if (res.success && res.data?.quarantined_agents) {
        setQuarantinedAgents(res.data.quarantined_agents);
      } else {
        setQuarantinedAgents([]);
      }
    } catch {
      setQuarantinedAgents([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSoarState();
  }, []);

  const handleQuarantine = async () => {
    if (!actionAgentId.trim()) return;
    setSubmitting(true);
    try {
      const res = await apiClient.quarantineAgent(actionAgentId.trim(), actionReason);
      if (res.success) {
        setNotification({ message: `Agent '${actionAgentId}' quarantined successfully.`, type: 'success' });
        setActionAgentId('');
        fetchSoarState();
      } else {
        setNotification({ message: res.error || 'Failed to quarantine agent.', type: 'error' });
      }
    } catch (err) {
      setNotification({ message: err instanceof Error ? err.message : 'Error executing quarantine', type: 'error' });
    } finally {
      setSubmitting(false);
    }
  };

  const handleRelease = async (agentId: string) => {
    setSubmitting(true);
    try {
      const res = await apiClient.releaseAgent(agentId);
      if (res.success) {
        setNotification({ message: `Agent '${agentId}' released from quarantine.`, type: 'success' });
        fetchSoarState();
      } else {
        setNotification({ message: res.error || 'Failed to release agent.', type: 'error' });
      }
    } catch (err) {
      setNotification({ message: err instanceof Error ? err.message : 'Error releasing agent', type: 'error' });
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div style={{ padding: '24px 32px', maxWidth: '1600px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '28px' }}>
      <ScrollStoryHUD chapters={SOAR_STORY_CHAPTERS} />

      {/* Header Banner */}
      <div className="glass-primary" style={{ padding: '24px 28px', borderRadius: 'var(--radius-lg)' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '6px' }}>
              <AlertOctagon size={24} style={{ color: 'var(--rose-danger)' }} />
              <h1 style={{ margin: 0, fontSize: '1.4rem', fontWeight: 700, color: 'var(--text-main)', letterSpacing: '0.02em' }}>
                Autonomous SOAR & Incident Remediation Ladder
              </h1>
            </div>
            <p style={{ margin: 0, fontSize: '0.85rem', color: 'var(--text-muted)' }}>
              Real-time automated incident handling, self-healing containment levels, and agent isolation administration.
            </p>
          </div>
          <button
            onClick={fetchSoarState}
            disabled={loading}
            className="glass-interactive"
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              padding: '8px 16px',
              borderRadius: 'var(--radius-md)',
              border: '1px solid var(--color-border)',
              backgroundColor: 'var(--color-surface)',
              color: 'var(--color-text)',
              cursor: 'pointer',
              fontSize: '0.85rem',
              fontWeight: 600,
            }}
          >
            <RefreshCw size={14} className={loading ? 'spin' : ''} />
            Refresh Roster
          </button>
        </div>
      </div>

      {notification && (
        <div style={{
          padding: '12px 16px',
          borderRadius: 'var(--radius-sm)',
          backgroundColor: notification.type === 'success' ? 'var(--glass-status-op-bg)' : 'var(--glass-status-err-bg)',
          border: notification.type === 'success' ? '1px solid var(--emerald-border)' : '1px solid var(--rose-border)',
          color: notification.type === 'success' ? 'var(--emerald-success)' : 'var(--rose-danger)',
          fontSize: '0.85rem',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
        }}>
          <span>{notification.message}</span>
          <button onClick={() => setNotification(null)} style={{ background: 'none', border: 'none', color: 'inherit', cursor: 'pointer', fontWeight: 700 }}>×</button>
        </div>
      )}

      {/* Section 1: 5-Tier Response Ladder */}
      <div id="soar-ladder" className="glass-card" style={{ padding: '24px', borderRadius: 'var(--radius-md)' }}>
        <h3 style={{ margin: '0 0 16px 0', fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)' }}>
          Autonomous 5-Tier Mitigation Ladder
        </h3>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '14px' }}>
          {[
            { tier: 'TIER 1', name: 'Token Throttling', trigger: 'Runaway token / cost spike', icon: <Clock size={20} />, color: 'var(--color-primary)' },
            { tier: 'TIER 2', name: 'Circuit Breaker Trip', trigger: 'Error loop or ping-pong ping', icon: <Zap size={20} />, color: 'var(--amber-warning)' },
            { tier: 'TIER 3', name: 'WASM Epoch Interrupt', trigger: 'Instruction epoch timeout', icon: <Cpu size={20} />, color: 'var(--amber-warning)' },
            { tier: 'TIER 4', name: 'Capability Revocation', trigger: 'ZK hash / policy violation', icon: <Lock size={20} />, color: 'var(--color-accent)' },
            { tier: 'TIER 5', name: 'Quarantine & Invalidation', trigger: 'Severe attack or shadow DID', icon: <AlertOctagon size={20} />, color: 'var(--rose-danger)' },
          ].map((step) => (
            <div
              key={step.tier}
              style={{
                padding: '16px',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--color-surface)',
                border: '1px solid var(--color-border)',
                display: 'flex',
                flexDirection: 'column',
                gap: '8px',
                position: 'relative',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <span style={{ fontSize: '0.7rem', fontFamily: 'var(--font-mono)', fontWeight: 700, color: step.color }}>
                  {step.tier}
                </span>
                <span style={{ color: step.color }}>{step.icon}</span>
              </div>
              <div style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)' }}>
                {step.name}
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                {step.trigger}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Section 2 & 3: Active Quarantine Roster & Manual Remediation */}
      <div id="soar-quarantine" style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: '24px', alignItems: 'start' }}>
        {/* Left: Quarantine Roster */}
        <div className="glass-card" style={{ padding: '22px', borderRadius: 'var(--radius-md)' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Lock size={18} style={{ color: 'var(--rose-danger)' }} />
              <h3 style={{ margin: 0, fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)' }}>
                Active Quarantined Workloads ({quarantinedAgents.length})
              </h3>
            </div>
            <span className="glass-status" style={{
              fontSize: '0.65rem',
              fontFamily: 'var(--font-mono)',
              padding: '2px 8px',
              borderRadius: 'var(--radius-xs)',
              backgroundColor: quarantinedAgents.length > 0 ? 'var(--rose-glow)' : 'var(--color-secondary-bg)',
              color: quarantinedAgents.length > 0 ? 'var(--rose-danger)' : 'var(--emerald-success)',
              border: '1px solid var(--color-border)',
            }}>
              {quarantinedAgents.length > 0 ? 'ACTIVE ISOLATIONS' : 'ALL AGENTS CLEAR'}
            </span>
          </div>

          {loading ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              <Skeleton style={{ height: '60px', borderRadius: 'var(--radius-sm)' }} />
              <Skeleton style={{ height: '60px', borderRadius: 'var(--radius-sm)' }} />
            </div>
          ) : quarantinedAgents.length === 0 ? (
            <div style={{
              padding: '28px',
              borderRadius: 'var(--radius-sm)',
              border: '1px dashed var(--color-border)',
              textAlign: 'center',
            }}>
              <CheckCircle size={32} style={{ color: 'var(--emerald-success)', margin: '0 auto 10px' }} />
              <div style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-main)', marginBottom: '4px' }}>
                Zero Quarantined Workloads
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                All 8 swarms and 80 subagents are operating normally within verified security baselines.
              </div>
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              {quarantinedAgents.map((agentId) => (
                <div
                  key={agentId}
                  style={{
                    padding: '14px 16px',
                    borderRadius: 'var(--radius-sm)',
                    border: '1px solid var(--rose-border)',
                    backgroundColor: 'var(--glass-status-err-bg)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                  }}
                >
                  <div>
                    <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--rose-danger)', fontFamily: 'var(--font-mono)' }}>
                      {agentId}
                    </div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                      Status: Isolated via SOAR Autonomous Response
                    </div>
                  </div>
                  <button
                    onClick={() => handleRelease(agentId)}
                    disabled={submitting}
                    className="glass-interactive"
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '6px',
                      padding: '6px 12px',
                      borderRadius: 'var(--radius-xs)',
                      backgroundColor: 'var(--color-surface)',
                      color: 'var(--emerald-success)',
                      border: '1px solid var(--emerald-success)',
                      fontSize: '0.75rem',
                      fontWeight: 600,
                      cursor: submitting ? 'not-allowed' : 'pointer',
                    }}
                  >
                    <Unlock size={14} />
                    Release
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Right: Manual Quarantine Trigger */}
        <div id="soar-manual" className="glass-card" style={{ padding: '22px', borderRadius: 'var(--radius-md)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
            <ShieldAlert size={18} style={{ color: 'var(--amber-warning)' }} />
            <h3 style={{ margin: 0, fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)' }}>
              Administrative Containment Trigger
            </h3>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
            <div>
              <label style={{ display: 'block', fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '6px' }}>
                Agent ID or DID to Quarantine
              </label>
              <input
                type="text"
                placeholder="e.g. finance_agent_fraud_detector"
                value={actionAgentId}
                onChange={(e) => setActionAgentId(e.target.value)}
                style={{
                  width: '100%',
                  padding: '8px 12px',
                  fontSize: '0.85rem',
                  fontFamily: 'var(--font-mono)',
                  borderRadius: 'var(--radius-sm)',
                  border: '1px solid var(--color-border)',
                  backgroundColor: 'var(--color-input-bg)',
                  color: 'var(--color-text)',
                  boxSizing: 'border-box',
                }}
              />
            </div>

            <div>
              <label style={{ display: 'block', fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '6px' }}>
                Containment Justification
              </label>
              <input
                type="text"
                placeholder="Audit reason"
                value={actionReason}
                onChange={(e) => setActionReason(e.target.value)}
                style={{
                  width: '100%',
                  padding: '8px 12px',
                  fontSize: '0.85rem',
                  borderRadius: 'var(--radius-sm)',
                  border: '1px solid var(--color-border)',
                  backgroundColor: 'var(--color-input-bg)',
                  color: 'var(--color-text)',
                  boxSizing: 'border-box',
                }}
              />
            </div>

            <button
              onClick={handleQuarantine}
              disabled={submitting || !actionAgentId.trim()}
              className="glass-interactive"
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '8px',
                padding: '12px 18px',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--rose-danger)',
                color: '#fff',
                border: 'none',
                fontWeight: 700,
                fontSize: '0.85rem',
                cursor: submitting || !actionAgentId.trim() ? 'not-allowed' : 'pointer',
                opacity: submitting || !actionAgentId.trim() ? 0.6 : 1,
                boxShadow: '0 0 14px var(--rose-glow)',
              }}
            >
              <Lock size={16} />
              {submitting ? 'Executing Containment...' : 'Trigger Immediate Quarantine'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
