import React, { useState, useEffect } from 'react';
import {
  History,
  ShieldCheck,
  Search,
  Download,
  CheckCircle,
  AlertTriangle,
  ChevronRight,
  ExternalLink,
  RefreshCw,
  Hash,
} from 'lucide-react';
import { apiClient } from '../services/apiClient';
import type { DagEventNode, DagVerifyResult } from '../types';
import { DegradationState } from '../components/DegradationState';
import { SkeletonTable } from '../components/skeletons';
import { ScrollStoryHUD } from '../components/ScrollStoryHUD';
import type { StoryChapter } from '../components/ScrollStoryHUD';

const AUDIT_STORY_CHAPTERS: StoryChapter[] = [
  {
    id: 'audit-overview',
    label: '01 // MERKLE DAG',
    title: 'SHA3-256 Cryptographic Flight Recorder',
    summary: 'Immutable audit ledger integrity verification and OTel/CEF log export.',
  },
  {
    id: 'audit-ledger',
    label: '02 // EVENT STREAM',
    title: 'Immutable Ledger Event Sequence',
    summary: 'Chronological timeline of all 12-stage validation decisions and hashes.',
  },
  {
    id: 'audit-forensics',
    label: '03 // FORENSIC AUDIT',
    title: 'Forensic DAG Node & Proof Inspector',
    summary: 'Deep SHA3-256 hash inspection, parent XOR linkage, and inclusion proofs.',
  },
];

export const AuditActivityView: React.FC = () => {
  const [events, setEvents] = useState<DagEventNode[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filterType, setFilterType] = useState<string>('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedEvent, setSelectedEvent] = useState<DagEventNode | null>(null);

  const [verifying, setVerifying] = useState(false);
  const [verifyResult, setVerifyResult] = useState<DagVerifyResult | null>(null);
  const [merkleProof, setMerkleProof] = useState<Record<string, unknown> | null>(null);

  const fetchEvents = async () => {
    setLoading(true);
    setError(null);
    const res = await apiClient.getDagEvents({ limit: 100 });
    if (res.success && res.data?.events) {
      setEvents(res.data.events);
    } else {
      setError(res.error || 'Failed to retrieve Merkle DAG ledger events from backend');
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchEvents();
  }, []);

  const handleVerifyLedger = async () => {
    setVerifying(true);
    const res = await apiClient.verifyDag();
    if (res.success && res.data) {
      setVerifyResult(res.data);
    }
    setVerifying(false);
  };

  const handleInspectMerkleProof = async (nodeId: string) => {
    const res = await apiClient.getMerkleProof(nodeId);
    if (res.success && res.data) {
      setMerkleProof(res.data as Record<string, unknown>);
    }
  };

  const handleExport = async (format: 'json' | 'cef') => {
    const res = await apiClient.exportAuditLogs(format);
    if (res.success && res.data) {
      const dataStr = typeof res.data === 'string' ? res.data : JSON.stringify(res.data, null, 2);
      const blob = new Blob([dataStr], { type: format === 'json' ? 'application/json' : 'text/plain' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `walmerklx_flight_recorder.${format === 'json' ? 'json' : 'txt'}`;
      a.click();
      URL.revokeObjectURL(url);
    }
  };

  const filteredEvents = events.filter((ev) => {
    const matchesSearch =
      ev.node_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      ev.request_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      ev.agent_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      ev.event_type.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesType = filterType === 'all' || ev.event_type === filterType;
    return matchesSearch && matchesType;
  });

  return (
    <div style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '20px', height: 'calc(100vh - 68px)', overflowY: 'auto', boxSizing: 'border-box' }}>
      {/* Scrolltelling Narrative HUD */}
      <ScrollStoryHUD chapters={AUDIT_STORY_CHAPTERS} />

      {/* Chapter 1: Top Banner & Actions */}
      <section id="audit-overview" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 01 // MERKLE DAG FLIGHT RECORDER & INTEGRITY
        </div>
        <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px', flexWrap: 'wrap', gap: '12px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <History size={22} color="var(--cyan-primary)" />
              <h2 style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
                SHA3-256 CRYPTOGRAPHIC MERKLE DAG AUDIT FLIGHT RECORDER
              </h2>
            </div>

            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
              <button
                className="btn-cyber-secondary"
                onClick={fetchEvents}
                disabled={loading}
                title="Refresh ledger events"
                style={{ fontSize: '0.75rem' }}
              >
                <RefreshCw size={14} className={loading ? 'spin-anim' : ''} />
                <span>Refresh</span>
              </button>
              <button
                className="btn-cyber-secondary"
                onClick={() => handleExport('json')}
                style={{ fontSize: '0.75rem' }}
              >
                <Download size={14} />
                <span>Export OTel JSON</span>
              </button>
              <button
                className="btn-cyber-secondary"
                onClick={() => handleExport('cef')}
                style={{ fontSize: '0.75rem' }}
              >
                <Download size={14} />
                <span>Export CEF Syslog</span>
              </button>
              <button
                className="btn-cyber-primary"
                onClick={handleVerifyLedger}
                disabled={verifying}
                style={{ fontSize: '0.75rem' }}
              >
                <ShieldCheck size={14} />
                <span>{verifying ? 'Auditing Ledger...' : 'Audit DAG Proofs'}</span>
              </button>
            </div>
          </div>

          <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
            Every decision, capability verification, OPA evaluation, and telemetry event is cryptographically hashed with SHA3-256 and chained into an immutable Directed Acyclic Graph (DAG) with parent XOR link integrity.
          </p>

          {verifyResult && (
            <div style={{
              marginTop: '14px',
              padding: '12px 16px',
              borderRadius: '8px',
              backgroundColor: verifyResult.corrupted_nodes === 0 ? 'var(--glass-status-op-bg)' : 'var(--glass-status-err-bg)',
              border: `1px solid ${verifyResult.corrupted_nodes === 0 ? 'var(--emerald-border)' : 'var(--rose-border)'}`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              fontFamily: 'var(--font-mono)',
              fontSize: '0.8rem',
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                {verifyResult.corrupted_nodes === 0 ? (
                  <CheckCircle size={16} color="var(--emerald-success)" />
                ) : (
                  <AlertTriangle size={16} color="var(--rose-danger)" />
                )}
                <span>
                  <strong>DAG Audit Integrity:</strong> {verifyResult.integrity} — Total Nodes: {verifyResult.total}, Verified: {verifyResult.verified_nodes}, Corrupted: {verifyResult.corrupted_nodes}
                </span>
              </div>
              <span style={{ color: verifyResult.corrupted_nodes === 0 ? 'var(--emerald-success)' : 'var(--rose-danger)', fontWeight: 700 }}>
                {verifyResult.corrupted_nodes === 0 ? 'CRYPTOGRAPHIC INTEGRITY CONFIRMED' : 'LEDGER CORRUPTION DETECTED'}
              </span>
            </div>
          )}
        </div>
      </section>

      {/* Chapter 2: Ledger Events Sequence */}
      <section id="audit-ledger" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 02 // IMMUTABLE LEDGER FLIGHT STREAM ({filteredEvents.length} NODES)
        </div>
        <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
          {/* Filters Bar */}
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px', gap: '12px', flexWrap: 'wrap' }}>
            <div style={{ position: 'relative', flex: 1, minWidth: '240px' }}>
              <Search size={16} color="var(--text-muted)" style={{ position: 'absolute', left: '12px', top: '11px' }} />
              <input
                type="text"
                className="cyber-input"
                placeholder="Filter by hash, request ID, event type, agent DID..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                style={{ paddingLeft: '38px', fontSize: '0.8rem' }}
              />
            </div>

            <select
              className="cyber-select"
              value={filterType}
              onChange={(e) => setFilterType(e.target.value)}
              style={{ width: '220px', fontSize: '0.8rem' }}
            >
              <option value="all">All Event Types</option>
              <option value="INTERCEPT_DECISION">INTERCEPT_DECISION</option>
              <option value="CAPABILITY_VERIFIED">CAPABILITY_VERIFIED</option>
              <option value="IDENTITY_VERIFIED">IDENTITY_VERIFIED</option>
              <option value="OPA_DECISION">OPA_DECISION</option>
              <option value="SIEM_ANALYSIS">SIEM_ANALYSIS</option>
              <option value="PROVENANCE_REGISTERED">PROVENANCE_REGISTERED</option>
            </select>
          </div>

          {error ? (
            <DegradationState status="UNAVAILABLE" message={error} onRetry={fetchEvents} />
          ) : loading && events.length === 0 ? (
            <div aria-busy="true">
              <SkeletonTable rows={6} columns={4} rowHeight={48} />
            </div>
          ) : filteredEvents.length === 0 ? (
            <DegradationState
              status="EMPTY"
              title="No Ledger Events Found"
              message="No DAG nodes matched the search query."
            />
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', maxHeight: '520px', overflowY: 'auto' }}>
              {filteredEvents.map((ev) => {
                const isSelected = selectedEvent?.node_id === ev.node_id;

                return (
                  <div
                    key={ev.node_id}
                    onClick={() => {
                      setSelectedEvent(ev);
                      handleInspectMerkleProof(ev.node_id);
                    }}
                    className="glass-interactive"
                    style={{
                      padding: '12px 14px',
                      borderRadius: 'var(--radius-md)',
                      backgroundColor: isSelected ? 'var(--glass-bg-interactive-hover)' : 'var(--glass-bg-secondary)',
                      border: isSelected ? '1px solid var(--cyan-primary)' : '1px solid var(--border-subtle)',
                      boxShadow: isSelected ? 'inset 0 1px 0 var(--glass-highlight), var(--glow-cyan)' : 'inset 0 1px 0 var(--glass-highlight-subtle)',
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      fontFamily: 'var(--font-mono)',
                      fontSize: '0.75rem',
                      gap: '12px',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px', minWidth: 0, flex: 1 }}>
                      <span className="badge-status badge-info" style={{ fontSize: '0.65rem', flexShrink: 0 }}>
                        {ev.event_type}
                      </span>
                      <span style={{ color: 'var(--text-secondary)', flexShrink: 0 }}>
                        {new Date(ev.timestamp * 1000).toLocaleTimeString()}
                      </span>
                      <span style={{ color: 'var(--text-main)', fontWeight: 600 }} className="truncate-token" title={ev.agent_id}>
                        {ev.agent_id}
                      </span>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flexShrink: 0 }}>
                      <span style={{ color: 'var(--text-muted)', whiteSpace: 'nowrap' }} title={ev.hash || 'genesis'}>
                        Hash: {ev.hash ? ev.hash.slice(0, 12) + '...' : 'genesis'}
                      </span>
                      <ChevronRight size={14} color={isSelected ? 'var(--cyan-primary)' : 'var(--text-muted)'} />
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </section>

      {/* Chapter 3: Forensic Node Inspection Drawer */}
      <section id="audit-forensics" className="scrollstory-section">
        <div className="story-step-badge">
          CHAPTER 03 // FORENSIC DAG NODE & INCLUSION PROOF INSPECTOR
        </div>
        {selectedEvent ? (
          <div className="cyber-card story-card-narrative" style={{ padding: '20px', borderColor: 'var(--cyan-primary)', display: 'flex', flexDirection: 'column', gap: '14px' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '8px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', minWidth: 0 }}>
                <Hash size={18} color="var(--cyan-primary)" style={{ flexShrink: 0 }} />
                <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }} className="truncate">
                  DAG NODE FORENSIC INSPECTION: {selectedEvent.node_id}
                </h3>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexShrink: 0 }}>
                <button
                  className="btn-cyber-secondary"
                  onClick={() => handleInspectMerkleProof(selectedEvent.node_id)}
                  style={{ padding: '4px 8px', fontSize: '0.7rem', display: 'flex', alignItems: 'center', gap: '4px', flexShrink: 0 }}
                >
                  <ExternalLink size={12} />
                  <span>Verify Proof</span>
                </button>
                <button
                  className="btn-cyber-secondary"
                  onClick={() => setSelectedEvent(null)}
                  style={{ padding: '4px 8px', fontSize: '0.7rem', flexShrink: 0 }}
                >
                  Close
                </button>
              </div>
            </div>

            <div
              className="glass-secondary"
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
                gap: '10px',
                padding: '14px',
                borderRadius: 'var(--radius-md)',
                fontFamily: 'var(--font-mono)',
                fontSize: '0.725rem',
              }}
            >
              <div>
                <span style={{ color: 'var(--text-muted)' }}>NODE ID:</span> <span style={{ color: 'var(--cyan-primary)', wordBreak: 'break-all' }}>{selectedEvent.node_id}</span>
              </div>
              <div>
                <span style={{ color: 'var(--text-muted)' }}>REQUEST ID:</span> <span style={{ color: 'var(--text-main)', wordBreak: 'break-all' }}>{selectedEvent.request_id}</span>
              </div>
              <div>
                <span style={{ color: 'var(--text-muted)' }}>TIMESTAMP:</span> <span style={{ color: 'var(--text-main)' }}>{new Date(selectedEvent.timestamp * 1000).toISOString()}</span>
              </div>
              <div>
                <span style={{ color: 'var(--text-muted)' }}>SHA3-256 HASH:</span> <span style={{ color: 'var(--emerald-success)', wordBreak: 'break-all' }}>{selectedEvent.hash}</span>
              </div>
            </div>

            <div>
              <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '4px' }}>
                Event Data Payload:
              </div>
              <div className="code-box" style={{ maxHeight: '180px' }}>
                {JSON.stringify(selectedEvent.event_data, null, 2)}
              </div>
            </div>

            {merkleProof && (
              <div>
                <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--cyan-primary)', marginBottom: '4px', fontFamily: 'var(--font-mono)' }}>
                  Cryptographic Merkle Proof:
                </div>
                <div className="code-box" style={{ maxHeight: '140px' }}>
                  {JSON.stringify(merkleProof, null, 2)}
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="cyber-card" style={{ padding: '24px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.8rem', fontFamily: 'var(--font-mono)' }}>
            SELECT ANY DAG EVENT IN CHAPTER 02 TO AUDIT ITS MERKLE INCLUSION PROOF AND PAYLOAD HASH
          </div>
        )}
      </section>
    </div>
  );
};
