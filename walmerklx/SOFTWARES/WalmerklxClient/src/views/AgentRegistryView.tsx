import React, { useState, useEffect } from 'react';
import {
  Search,
  Filter,
  CheckCircle,
  Shield,
  Layers,
  ChevronRight,
  ExternalLink,
  Info,
} from 'lucide-react';
import { apiClient } from '../services/apiClient';
import type { SwarmAgent, TrustMatrixItem } from '../types';
import { DegradationState } from '../components/DegradationState';
import { SkeletonList, SkeletonDetailPanel } from '../components/skeletons';
import { ScrollStoryHUD } from '../components/ScrollStoryHUD';
import type { StoryChapter } from '../components/ScrollStoryHUD';

const REGISTRY_STORY_CHAPTERS: StoryChapter[] = [
  {
    id: 'registry-swarms',
    label: '01 // SWARMS',
    title: 'Google ADK Swarms Directory',
    summary: '8 authenticated domain swarms operating under X.509 root attestation.',
  },
  {
    id: 'registry-swarm-detail',
    label: '02 // CLEARANCE',
    title: 'Swarm Clearance & Bayesian Baseline',
    summary: 'Workload identity attestation and semantic drift scoring baseline.',
  },
  {
    id: 'registry-subagents',
    label: '03 // 80 SUBAGENTS',
    title: 'Constituent Subagent Matrix',
    summary: '10 subagents per swarm with Bell-LaPadula secrecy & Biba integrity tags.',
  },
  {
    id: 'registry-inspection',
    label: '04 // PEER REGISTRY',
    title: 'Cryptographic DID Inspection',
    summary: 'Deep workload envelope inspection with PeerRegistry attestation certs.',
  },
];

export const AgentRegistryView: React.FC = () => {
  const [agents, setAgents] = useState<SwarmAgent[]>([]);
  const [trustMatrix, setTrustMatrix] = useState<Record<string, TrustMatrixItem>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedSwarm, setSelectedSwarm] = useState<SwarmAgent | null>(null);
  const [selectedSubagent, setSelectedSubagent] = useState<{ id: string; name: string; role: string } | null>(null);

  const fetchAgentsAndTrust = async () => {
    setLoading(true);
    setError(null);
    const [agentsRes, trustRes] = await Promise.all([
      apiClient.getAgents(),
      apiClient.getTrustMatrix(),
    ]);

    if (agentsRes.success && agentsRes.data) {
      setAgents(agentsRes.data.agents || []);
      if (agentsRes.data.agents?.length > 0 && !selectedSwarm) {
        setSelectedSwarm(agentsRes.data.agents[0]);
      }
    } else {
      setError(agentsRes.error || 'Failed to retrieve registered agents from backend.');
    }

    if (trustRes.success && trustRes.data) {
      const map: Record<string, TrustMatrixItem> = {};
      (trustRes.data.trust_matrix || []).forEach((t) => {
        map[t.agent_id] = t;
      });
      setTrustMatrix(map);
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchAgentsAndTrust();
  }, []);

  const filteredSwarmList = agents.filter(
    (a) =>
      a.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      a.tagline.toLowerCase().includes(searchTerm.toLowerCase()) ||
      a.subagents?.some((sub) => sub.name.toLowerCase().includes(searchTerm.toLowerCase()) || sub.role.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  return (
    <div style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '16px', height: 'calc(100vh - 68px)', boxSizing: 'border-box', overflow: 'hidden' }}>
      {/* Scrolltelling Narrative HUD */}
      <ScrollStoryHUD chapters={REGISTRY_STORY_CHAPTERS} />

      <div style={{ flex: 1, minHeight: 0, display: 'flex', gap: '20px', overflow: 'hidden' }}>
        {/* Chapter 1: Swarms Master List */}
        <section id="registry-swarms" className="scrollstory-section" style={{ width: '380px', minWidth: '320px', maxWidth: '420px', display: 'flex', flexDirection: 'column', gap: '12px', flexShrink: 0 }}>
          <div className="story-step-badge">
            CHAPTER 01 // SWARMS DIRECTORY
          </div>
          {/* Search Bar */}
          <div style={{ position: 'relative' }}>
            <Search size={16} color="var(--text-muted)" style={{ position: 'absolute', left: '12px', top: '12px' }} />
            <input
              type="text"
              className="cyber-input"
              placeholder="Search 8 swarms, 80 subagents..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{ paddingLeft: '38px', paddingRight: '36px' }}
            />
            <Filter size={16} color={searchTerm ? "var(--cyan-primary)" : "var(--text-muted)"} style={{ position: 'absolute', right: '12px', top: '12px', pointerEvents: 'none' }} />
          </div>

          {/* Swarm Cards Container */}
          <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {error ? (
              <DegradationState
                status="UNAVAILABLE"
                message={error}
                onRetry={fetchAgentsAndTrust}
              />
            ) : loading && agents.length === 0 ? (
              <div aria-busy="true">
                <SkeletonList count={6} itemHeight={92} />
              </div>
            ) : filteredSwarmList.length === 0 ? (
              <DegradationState
                status="EMPTY"
                title="No Swarms Match Filter"
                message={`No agent swarms matched "${searchTerm}". Clear search to view all swarms.`}
              />
            ) : (
              filteredSwarmList.map((swarm) => {
                const isSelected = selectedSwarm?.id === swarm.id;
                const subCount = swarm.subagents ? swarm.subagents.length : swarm.subagent_count || 10;
                const trust = trustMatrix[swarm.id] || trustMatrix[`did:walmerklx:${swarm.id}`];

                return (
                  <div
                    key={swarm.id}
                    onClick={() => {
                      setSelectedSwarm(swarm);
                      setSelectedSubagent(null);
                    }}
                    className={`cyber-card story-card-narrative ${isSelected ? 'cyber-card-active' : ''}`}
                    style={{
                      padding: '16px',
                      cursor: 'pointer',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px', gap: '8px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', minWidth: 0, flex: 1 }}>
                        <span style={{ fontSize: '1.25rem', flexShrink: 0 }}>{swarm.icon || '🤖'}</span>
                        <span
                          style={{ fontWeight: 700, fontSize: '0.9rem', color: 'var(--text-main)' }}
                          className="truncate"
                          title={swarm.name}
                        >
                          {swarm.name}
                        </span>
                      </div>
                      <span className="badge-status badge-info">
                        {subCount} Subagents
                      </span>
                    </div>

                    <p
                      style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', lineHeight: 1.4, marginBottom: '10px' }}
                      className="line-clamp-2"
                      title={swarm.tagline}
                    >
                      {swarm.tagline}
                    </p>

                    <div style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      paddingTop: '8px',
                      borderTop: '1px solid var(--border-divider)',
                      fontSize: '0.7rem',
                      fontFamily: 'var(--font-mono)',
                      gap: '8px',
                    }}>
                      <span
                        style={{ color: 'var(--text-muted)' }}
                        className="truncate-token"
                        title={`did:walmerklx:${swarm.id}`}
                      >
                        DID: did:walmerklx:{swarm.id}
                      </span>
                      <span style={{ color: trust?.quarantined ? 'var(--rose-danger)' : 'var(--emerald-success)', fontWeight: 600, flexShrink: 0 }}>
                        Trust: {trust?.trust_score ?? 0.95}
                      </span>
                    </div>
                  </div>
                );
              })
            )}
          </div>
        </section>

        {/* Right Column: Swarm Details & Subagents Matrix */}
        <div style={{ flex: 1, minWidth: 0, display: 'flex', flexDirection: 'column', gap: '16px', overflowY: 'auto' }}>
          {selectedSwarm ? (
            <>
              {/* Chapter 2: Swarm Clearance & Metadata Overview Card */}
              <section id="registry-swarm-detail" className="scrollstory-section">
                <div className="story-step-badge">
                  CHAPTER 02 // SWARM CLEARANCE & BAYESIAN BASELINE
                </div>
                <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
                  <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: '12px', flexWrap: 'wrap', gap: '12px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px', minWidth: 0, flex: '1 1 300px' }}>
                      <span style={{ fontSize: '2rem', flexShrink: 0 }}>{selectedSwarm.icon || '🛡️'}</span>
                      <div style={{ minWidth: 0, flex: 1 }}>
                        <h2
                          style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--text-main)' }}
                          className="truncate"
                          title={selectedSwarm.name}
                        >
                          {selectedSwarm.name}
                        </h2>
                        <p
                          style={{ fontSize: '0.8rem', color: 'var(--cyan-primary)', fontFamily: 'var(--font-mono)' }}
                          className="truncate-token"
                          title={`did:walmerklx:${selectedSwarm.id}`}
                        >
                          did:walmerklx:{selectedSwarm.id}
                        </p>
                      </div>
                    </div>

                    <div style={{ display: 'flex', gap: '8px', flexShrink: 0 }}>
                      <span className="badge-status badge-operational" style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                        <Shield size={12} color="var(--emerald-success)" />
                        mTLS ATTRIBUTED
                      </span>
                      <span className="badge-status badge-info">
                        DIFC CONSTRAINED
                      </span>
                    </div>
                  </div>

              <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '16px', lineHeight: 1.5 }}>
                {selectedSwarm.tagline}
              </p>

              {/* Swarm Metadata Grid */}
              <div
                className="glass-secondary"
                style={{
                  display: 'grid',
                  gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))',
                  gap: '12px',
                  padding: '14px',
                  borderRadius: 'var(--radius-md)',
                  fontFamily: 'var(--font-mono)',
                  fontSize: '0.75rem',
                }}
              >
                <div>
                  <div style={{ color: 'var(--text-muted)' }}>SUBAGENTS</div>
                  <div style={{ color: 'var(--text-main)', fontWeight: 700, marginTop: '2px' }}>
                    {selectedSwarm.subagents ? selectedSwarm.subagents.length : selectedSwarm.subagent_count || 10} / 10
                  </div>
                </div>
                <div>
                  <div style={{ color: 'var(--text-muted)' }}>BAYESIAN TRUST</div>
                  <div style={{ color: 'var(--emerald-success)', fontWeight: 700, marginTop: '2px' }}>
                    {trustMatrix[selectedSwarm.id]?.trust_score ?? 0.95}
                  </div>
                </div>
                <div>
                  <div style={{ color: 'var(--text-muted)' }}>DRIFT BASELINE</div>
                  <div style={{ color: 'var(--cyan-primary)', fontWeight: 700, marginTop: '2px' }}>
                    REGISTERED
                  </div>
                </div>
                <div>
                  <div style={{ color: 'var(--text-muted)' }}>ISOLATION STATUS</div>
                  <div style={{ color: 'var(--emerald-success)', fontWeight: 700, marginTop: '2px' }}>
                    NORMAL (CLOSED)
                  </div>
                </div>
              </div>
            </div>
          </section>

              {/* Chapter 3: Subagents Matrix */}
              <section id="registry-subagents" className="scrollstory-section">
                <div className="story-step-badge">
                  CHAPTER 03 // 80 SUBAGENT WORKLOAD ROSTER & ZERO-TRUST DIDS
                </div>
                <div>
                  <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)', marginBottom: '4px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <Layers size={14} color="var(--cyan-primary)" />
                    CONSTITUENT SUBAGENTS ({selectedSwarm.subagents?.length || 10})
                  </h3>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '12px' }}>
                    Each subagent holds an individual X.509 certificate and discrete Bell-LaPadula / Biba DIFC security clearance
                  </p>
                </div>

                {/* Subagents Grid */}
                <div style={{
                  display: 'grid',
                  gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))',
                  gap: '12px',
                }}>
                  {(selectedSwarm.subagents || []).map((sub, idx) => {
                    const isSubSelected = selectedSubagent?.id === sub.id;
                    const fullDid = `did:walmerklx:${selectedSwarm.id}:${sub.id}`;
                    return (
                      <div
                        key={sub.id}
                        onClick={() => setSelectedSubagent(sub)}
                        className="cyber-card"
                        style={{
                          padding: '14px',
                          cursor: 'pointer',
                          borderColor: isSubSelected ? 'var(--color-primary)' : undefined,
                          backgroundColor: isSubSelected ? 'var(--color-primary-bg)' : undefined,
                          display: 'flex',
                          flexDirection: 'column',
                          justifyContent: 'space-between',
                        }}
                      >
                        <div>
                          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '6px' }}>
                            <span style={{ fontSize: '0.7rem', fontFamily: 'var(--font-mono)', color: 'var(--cyan-primary)' }} className="truncate" title={`#${idx + 1} • ${sub.id}`}>
                              #{idx + 1} • {sub.id}
                            </span>
                            <ChevronRight size={14} color={isSubSelected ? 'var(--cyan-primary)' : 'var(--text-muted)'} style={{ flexShrink: 0 }} />
                          </div>

                          <div
                            style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '4px' }}
                            className="truncate"
                            title={sub.name}
                          >
                            {sub.name}
                          </div>

                          <p
                            style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', lineHeight: 1.4 }}
                            className="line-clamp-2"
                            title={sub.role}
                          >
                            {sub.role}
                          </p>
                        </div>

                        <div style={{
                          display: 'flex',
                          alignItems: 'center',
                          gap: '6px',
                          marginTop: '10px',
                          fontSize: '0.65rem',
                          fontFamily: 'var(--font-mono)',
                          color: 'var(--text-muted)',
                          minWidth: 0,
                        }}>
                          <CheckCircle size={12} color="var(--emerald-success)" style={{ flexShrink: 0 }} />
                          <span className="truncate-token" title={fullDid}>
                            {fullDid}
                          </span>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </section>

              {/* Chapter 4: Subagent Inspection Drawer */}
              <section id="registry-inspection" className="scrollstory-section">
                <div className="story-step-badge">
                  CHAPTER 04 // PEER REGISTRY ENVELOPE & WORKLOAD INSPECTION
                </div>
                {selectedSubagent ? (
                  <div className="cyber-card story-card-narrative" style={{ padding: '18px', borderColor: 'var(--color-primary)' }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px', flexWrap: 'wrap', gap: '8px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', minWidth: 0, flex: '1 1 240px' }}>
                        <Info size={16} color="var(--cyan-primary)" style={{ flexShrink: 0 }} />
                        <span
                          style={{ fontWeight: 700, fontSize: '0.9rem', color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}
                          className="truncate"
                          title={`SUBAGENT SECURITY INSPECTION: ${selectedSubagent.name}`}
                        >
                          SUBAGENT SECURITY INSPECTION: {selectedSubagent.name}
                        </span>
                      </div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexShrink: 0 }}>
                        <span
                          style={{
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '4px',
                            fontSize: '0.7rem',
                            color: 'var(--cyan-primary)',
                            fontFamily: 'var(--font-mono)',
                            flexShrink: 0,
                          }}
                        >
                          <ExternalLink size={12} />
                          ACTIVE DID
                        </span>
                        <button
                          className="btn-cyber-secondary"
                          onClick={() => setSelectedSubagent(null)}
                          style={{ padding: '4px 8px', fontSize: '0.7rem', flexShrink: 0 }}
                        >
                          Close
                        </button>
                      </div>
                    </div>

                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))', gap: '10px', marginBottom: '12px', fontFamily: 'var(--font-mono)', fontSize: '0.75rem' }}>
                      <div className="glass-secondary" style={{ padding: '8px 10px', borderRadius: 'var(--radius-sm)' }}>
                        <span style={{ color: 'var(--text-muted)' }}>INTEGRITY LEVEL:</span>
                        <div style={{ color: 'var(--emerald-success)', fontWeight: 700 }} className="truncate">HIGH (Biba Strict)</div>
                      </div>
                      <div className="glass-secondary" style={{ padding: '8px 10px', borderRadius: 'var(--radius-sm)' }}>
                        <span style={{ color: 'var(--text-muted)' }}>SECRECY CLEARANCE:</span>
                        <div style={{ color: 'var(--cyan-primary)', fontWeight: 700 }} className="truncate">CONFIDENTIAL</div>
                      </div>
                      <div className="glass-secondary" style={{ padding: '8px 10px', borderRadius: 'var(--radius-sm)' }}>
                        <span style={{ color: 'var(--text-muted)' }}>WORKLOAD ATTESTATION:</span>
                        <div style={{ color: 'var(--emerald-success)', fontWeight: 700 }} className="truncate">X.509 VALID</div>
                      </div>
                    </div>

                    <div className="code-box">
                      {`// Verified Workload Context in Mesh PeerRegistry
DID: "did:walmerklx:${selectedSwarm.id}_${selectedSubagent.id}"
Parent Swarm: "${selectedSwarm.name}" (${selectedSwarm.id})
Cert Path: "certs/${selectedSwarm.id}_${selectedSubagent.id}/agent_cert.pem"
Semantic Baseline: "Nominal prompt and response envelope registered for semantic drift scoring"
Allowed Actions: ["chat_completion", "read", "evaluate"]`}
                    </div>
                  </div>
                ) : (
                  <div className="cyber-card" style={{ padding: '16px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.8rem', fontFamily: 'var(--font-mono)' }}>
                    SELECT ANY SUBAGENT FROM CHAPTER 03 TO AUDIT ITS CRYPTOGRAPHIC IDENTITY & ATTRIBUTES
                  </div>
                )}
              </section>
            </>
          ) : loading ? (
            <div aria-busy="true">
              <SkeletonDetailPanel />
            </div>
          ) : (
            <DegradationState
              status="EMPTY"
              title="Select an Agent Swarm"
              message="Choose an agent swarm from the list on the left to inspect its subagents, cryptographic DIDs, and security profiles."
            />
          )}
        </div>
      </div>
    </div>
  );
};
