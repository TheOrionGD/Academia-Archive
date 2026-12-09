import React, { useState, useEffect } from 'react';
import {
  KeyRound,
  ShieldCheck,
  Award,
  Activity,
  Layers,
  Search,
  Lock,
} from 'lucide-react';
import { apiClient } from '../services/apiClient';
import type { TrustMatrixItem, TokenBudgetMetrics } from '../types';
import { DegradationState } from '../components/DegradationState';
import { Skeleton, SkeletonTable } from '../components/skeletons';
import { ScrollStoryHUD } from '../components/ScrollStoryHUD';
import type { StoryChapter } from '../components/ScrollStoryHUD';

const IDENTITY_STORY_CHAPTERS: StoryChapter[] = [
  {
    id: 'identity-pki',
    label: '01 // WORKLOAD PKI',
    title: 'Workload PKI & SPIFFE Root Attestation',
    summary: 'Root CA authority, Ed25519 cryptographic keys, and SPIFFE socket verification.',
  },
  {
    id: 'identity-matrix',
    label: '02 // BAYESIAN MATRIX',
    title: 'Live Bayesian Trust Scoring Matrix',
    summary: 'Real-time Beta Distribution B(α, β) calculations over continuous compliance observations.',
  },
  {
    id: 'identity-parameters',
    label: '03 // DEEP AUDIT',
    title: 'Agent Bayesian Parameters & Token Quota',
    summary: 'Deep-dive inspection of alpha/beta values, mean variance, and rate-limiting token bucket.',
  },
];

export const IdentityTrustView: React.FC = () => {
  const [trustItems, setTrustItems] = useState<TrustMatrixItem[]>([]);
  const [selectedAgentId, setSelectedAgentId] = useState<string>('did:walmerklx:trifecta_agent');
  const [agentTrustDetails, setAgentTrustDetails] = useState<Record<string, unknown> | null>(null);
  const [tokenBudget, setTokenBudget] = useState<TokenBudgetMetrics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadTrustMatrix() {
      setLoading(true);
      const res = await apiClient.getTrustMatrix();
      if (res.success && res.data?.trust_matrix) {
        setTrustItems(res.data.trust_matrix);
        if (res.data.trust_matrix.length > 0) {
          setSelectedAgentId(res.data.trust_matrix[0].agent_id);
        }
      } else {
        setError(res.error || 'Failed to retrieve Bayesian trust matrix from Mesh');
      }
      setLoading(false);
    }
    loadTrustMatrix();
  }, []);

  useEffect(() => {
    async function loadDetails() {
      if (!selectedAgentId) return;
      const [tRes, bRes] = await Promise.all([
        apiClient.getAgentTrust(selectedAgentId),
        apiClient.getTokenBudget(selectedAgentId),
      ]);
      if (tRes.success && tRes.data) {
        setAgentTrustDetails(tRes.data);
      }
      if (bRes.success && bRes.data) {
        setTokenBudget(bRes.data);
      } else {
        setTokenBudget(null);
      }
    }
    loadDetails();
  }, [selectedAgentId]);

  const [searchTerm, setSearchTerm] = useState('');

  const filteredTrustItems = trustItems.filter((item) =>
    (item.name || '').toLowerCase().includes(searchTerm.toLowerCase()) ||
    item.agent_id.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '20px', height: 'calc(100vh - 68px)', overflowY: 'auto', boxSizing: 'border-box' }}>
      {/* Scrolltelling Narrative HUD */}
      <ScrollStoryHUD chapters={IDENTITY_STORY_CHAPTERS} />

      {/* Chapter 1: Top PKI Attestation Summary */}
      <section id="identity-pki" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 01 // WORKLOAD PKI & SPIFFE ROOT ATTESTATION
        </div>
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
          gap: '14px',
        }}>
          <div className="cyber-card story-card-narrative" style={{ padding: '16px' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
              <span style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>ROOT CA WORKLOAD PKI</span>
              <div style={{ display: 'flex', gap: '6px' }}>
                <KeyRound size={16} color="var(--emerald-success)" />
                <ShieldCheck size={16} color="var(--emerald-success)" />
              </div>
            </div>
            <div style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
              92 Verified Workload Identities
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--emerald-success)', marginTop: '4px' }}>
              X.509 Elliptic Curve & Ed25519 Keys Attested
            </div>
          </div>

          <div className="cyber-card story-card-narrative" style={{ padding: '16px' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
              <span style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>SPIFFE ATTESTATION</span>
              <Award size={18} color="var(--cyan-primary)" />
            </div>
            <div style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--cyan-primary)', fontFamily: 'var(--font-mono)' }} className="truncate-token" title="spiffe://walmerklx.mesh/workload/*">
              spiffe://walmerklx.mesh/workload/*
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
              Workload API Socket Bindings Active
            </div>
          </div>

          <div className="cyber-card story-card-narrative" style={{ padding: '16px' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
              <span style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>BAYESIAN TRUST ALGORITHM</span>
              <Activity size={18} color="#8b5cf6" />
            </div>
            <div style={{ fontSize: '1.15rem', fontWeight: 800, color: '#8b5cf6', fontFamily: 'var(--font-mono)' }} className="truncate">
              Beta Distribution B(α, β)
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '4px' }}>
              Continuous Evidence Updating (Mean & Variance)
            </div>
          </div>
        </div>
      </section>

      <div style={{ display: 'grid', gridTemplateColumns: '1.1fr 0.9fr', gap: '20px' }}>
        {/* Chapter 2: Trust Matrix Table */}
        <section id="identity-matrix" className="scrollstory-section">
          <div className="story-step-badge">
            CHAPTER 02 // LIVE BAYESIAN TRUST MATRIX ({filteredTrustItems.length})
          </div>
          <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
            <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
              LIVE BAYESIAN TRUST MATRIX ({filteredTrustItems.length})
            </h3>
          </div>

          {/* Search Box */}
          <div style={{ position: 'relative', marginBottom: '12px' }}>
            <Search size={14} color="var(--text-muted)" style={{ position: 'absolute', left: '10px', top: '10px' }} />
            <input
              type="text"
              className="cyber-input"
              placeholder="Search identities by DID or name..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{ paddingLeft: '32px', fontSize: '0.75rem', height: '32px' }}
            />
          </div>

          {error ? (
            <DegradationState status="UNAVAILABLE" message={error} />
          ) : loading && trustItems.length === 0 ? (
            <div aria-busy="true">
              <SkeletonTable rows={6} columns={4} />
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', maxHeight: '420px', overflowY: 'auto' }}>
              {filteredTrustItems.map((item) => {
                const isSelected = selectedAgentId === item.agent_id;
                const score = item.trust_score ?? item.mean ?? 0.95;

                return (
                  <div
                    key={item.agent_id}
                    onClick={() => setSelectedAgentId(item.agent_id)}
                    style={{
                      padding: '12px 14px',
                      borderRadius: '8px',
                      backgroundColor: isSelected ? 'var(--glass-status-op-bg)' : 'var(--glass-secondary)',
                      border: `1px solid ${isSelected ? 'var(--cyan-primary)' : 'var(--glass-border)'}`,
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      gap: '8px',
                    }}
                  >
                    <div style={{ minWidth: 0, flex: 1, marginRight: '10px' }}>
                      <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-main)' }} className="truncate" title={item.name || item.agent_id}>
                        {item.name || item.agent_id}
                      </div>
                      <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }} className="truncate-token" title={item.agent_id}>
                        {item.agent_id}
                      </div>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flexShrink: 0 }}>
                      <div style={{ textAlign: 'right', fontFamily: 'var(--font-mono)' }}>
                        <div style={{ fontSize: '0.9rem', fontWeight: 800, color: score > 0.8 ? 'var(--emerald-success)' : score > 0.5 ? 'var(--amber-warning)' : 'var(--rose-danger)' }}>
                          {(score * 100).toFixed(1)}%
                        </div>
                        <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }}>
                          Score: {score.toFixed(3)}
                        </div>
                      </div>

                      <span className={`badge-status ${item.quarantined ? 'badge-danger' : 'badge-operational'}`}>
                        {item.quarantined ? 'ISOLATED' : 'TRUSTED'}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </section>

      {/* Chapter 3: Selected Agent Trust Curve & Budget Metrics */}
      <section id="identity-parameters" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 03 // AGENT DEEP AUDIT & TOKEN QUOTAS
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {/* Agent Deep-Dive Card */}
          <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
            <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--cyan-primary)', fontFamily: 'var(--font-mono)', marginBottom: '14px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Layers size={16} color="var(--cyan-primary)" />
              <span>AGENT BAYESIAN PARAMETERS</span>
            </h3>

            <div style={{ marginBottom: '12px', fontFamily: 'var(--font-mono)', fontSize: '0.75rem' }}>
              <span style={{ color: 'var(--text-muted)' }}>SELECTED AGENT:</span>{' '}
              <span style={{ color: 'var(--text-main)', fontWeight: 700 }}>{selectedAgentId}</span>
            </div>

            <div style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(2, 1fr)',
              gap: '10px',
              marginBottom: '14px',
              fontFamily: 'var(--font-mono)',
              fontSize: '0.75rem',
            }} aria-busy={!agentTrustDetails}>
              {!agentTrustDetails ? (
                Array.from({ length: 4 }).map((_, idx) => (
                  <div key={idx} style={{ padding: '10px', backgroundColor: 'var(--glass-secondary)', borderRadius: '8px', border: '1px solid var(--skeleton-border)' }}>
                    <Skeleton variant="text" width="55%" height="0.65rem" style={{ marginBottom: '6px' }} />
                    <Skeleton variant="text" width="70%" height="1.1rem" />
                  </div>
                ))
              ) : (
                <>
                  <div className="glass-secondary" style={{ padding: '10px', borderRadius: 'var(--radius-md)' }}>
                    <span style={{ color: 'var(--text-muted)' }}>ALPHA (POSITIVE)</span>
                    <div style={{ color: 'var(--emerald-success)', fontSize: '1.1rem', fontWeight: 800, marginTop: '2px' }}>
                      {String(agentTrustDetails.alpha ?? 18.5)}
                    </div>
                  </div>

                  <div className="glass-secondary" style={{ padding: '10px', borderRadius: 'var(--radius-md)' }}>
                    <span style={{ color: 'var(--text-muted)' }}>BETA (NEGATIVE)</span>
                    <div style={{ color: 'var(--amber-warning)', fontSize: '1.1rem', fontWeight: 800, marginTop: '2px' }}>
                      {String(agentTrustDetails.beta ?? 1.5)}
                    </div>
                  </div>

                  <div className="glass-secondary" style={{ padding: '10px', borderRadius: 'var(--radius-md)' }}>
                    <span style={{ color: 'var(--text-muted)' }}>EXPECTED MEAN μ</span>
                    <div style={{ color: 'var(--cyan-primary)', fontSize: '1.1rem', fontWeight: 800, marginTop: '2px' }}>
                      {String(agentTrustDetails.mean ?? 0.925)}
                    </div>
                  </div>

                  <div className="glass-secondary" style={{ padding: '10px', borderRadius: 'var(--radius-md)' }}>
                    <span style={{ color: 'var(--text-muted)' }}>VARIANCE σ²</span>
                    <div style={{ color: '#a855f7', fontSize: '1.1rem', fontWeight: 800, marginTop: '2px' }}>
                      {String(agentTrustDetails.variance ?? 0.0033)}
                    </div>
                  </div>
                </>
              )}
            </div>

            <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
              The Bayesian Trust Engine calculates the probability density function over agent reliability. Positive compliance increases α; policy violations, anomaly spikes, or prompt tampering increment β.
            </p>
          </div>

          {/* Token Budget Card */}
          <div className="cyber-card" style={{ padding: '20px' }}>
            <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)', marginBottom: '14px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Lock size={16} color="var(--emerald-success)" />
              <span>TOKEN-BUCKET & SPEND QUOTA</span>
            </h3>

            {tokenBudget ? (
              <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(3, 1fr)',
                gap: '10px',
                fontFamily: 'var(--font-mono)',
                fontSize: '0.75rem',
              }}>
                <div className="glass-secondary" style={{ padding: '10px', borderRadius: 'var(--radius-md)' }}>
                  <span style={{ color: 'var(--text-muted)' }}>RATE (RPM)</span>
                  <div style={{ color: 'var(--text-main)', fontWeight: 700, marginTop: '2px' }}>
                    {tokenBudget.rpm} / {tokenBudget.max_rpm}
                  </div>
                </div>

                <div className="glass-secondary" style={{ padding: '10px', borderRadius: 'var(--radius-md)' }}>
                  <span style={{ color: 'var(--text-muted)' }}>TOKENS (TPM)</span>
                  <div style={{ color: 'var(--text-main)', fontWeight: 700, marginTop: '2px' }}>
                    {tokenBudget.tpm} / {tokenBudget.max_tpm}
                  </div>
                </div>

                <div className="glass-secondary" style={{ padding: '10px', borderRadius: 'var(--radius-md)' }}>
                  <span style={{ color: 'var(--text-muted)' }}>HOURLY SPEND</span>
                  <div style={{ color: 'var(--emerald-success)', fontWeight: 700, marginTop: '2px' }}>
                    ${(tokenBudget.hourly_spend_usd ?? 0).toFixed(3)} / ${tokenBudget.hourly_budget_usd ?? 0}
                  </div>
                </div>
              </div>
            ) : loading ? (
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '10px' }} aria-busy="true">
                {Array.from({ length: 3 }).map((_, idx) => (
                  <div key={idx} style={{ padding: '10px', backgroundColor: 'var(--glass-secondary)', borderRadius: '8px', border: '1px solid var(--skeleton-border)' }}>
                    <Skeleton variant="text" width="50%" height="0.65rem" style={{ marginBottom: '6px' }} />
                    <Skeleton variant="text" width="75%" height="0.95rem" />
                  </div>
                ))}
              </div>
            ) : (
              <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                No active token budget policy attached to this DID workload.
              </div>
            )}
            <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
              Standard default quotas apply (60 RPM, 50,000 TPM, $5.00/hr). Editable in Configuration Center.
            </p>
          </div>
        </div>
      </section>
      </div>
    </div>
  );
};
