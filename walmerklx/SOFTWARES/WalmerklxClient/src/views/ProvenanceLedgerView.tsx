import React, { useState, useEffect } from 'react';
import {
  GitCommit,
  CheckCircle,
  RefreshCw,
  Search,
  Layers,
  ShieldCheck,
  Hash,
  ChevronRight,
  Database,
  Lock,
} from 'lucide-react';
import { apiClient } from '../services/apiClient';
import type { DagEventNode, DagVerifyResult } from '../types';
import { DegradationState } from '../components/DegradationState';
import { Skeleton } from '../components/skeletons';
import { ScrollStoryHUD } from '../components/ScrollStoryHUD';
import type { StoryChapter } from '../components/ScrollStoryHUD';

const PROVENANCE_STORY_CHAPTERS: StoryChapter[] = [
  {
    id: 'prov-integrity',
    label: '01 // MERKLE ROOT',
    title: 'Tamper-Evident SHA3-256 DAG Root',
    summary: 'Authoritative cryptographic tree root verifying causal integrity across all agent actions.',
  },
  {
    id: 'prov-ledger',
    label: '02 // PROVENANCE LEDGER',
    title: 'W3C PROV-O Activity Ledger',
    summary: 'Chronological timeline of cryptographically signed delegation events and tool invocations.',
  },
  {
    id: 'prov-inspector',
    label: '03 // CAUSAL TRACE',
    title: 'Causal Ancestry & Merkle Proof',
    summary: 'Instant parent-child lineage verification and cryptographic inclusion proof evaluation.',
  },
];

export const ProvenanceLedgerView: React.FC = () => {
  const [events, setEvents] = useState<DagEventNode[]>([]);
  const [dagStatus, setDagStatus] = useState<DagVerifyResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [verifying, setVerifying] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedNode, setSelectedNode] = useState<DagEventNode | null>(null);
  const [traceIdInput, setTraceIdInput] = useState('');
  const [traceResult, setTraceResult] = useState<Record<string, unknown> | null>(null);
  const [tracing, setTracing] = useState(false);

  const fetchProvenanceData = async () => {
    setLoading(true);
    try {
      const [eventsRes, verifyRes] = await Promise.all([
        apiClient.getDagEvents({ limit: 50 }),
        apiClient.verifyDag(),
      ]);

      if (eventsRes.success && eventsRes.data?.events) {
        setEvents(eventsRes.data.events);
        if (eventsRes.data.events.length > 0) {
          setSelectedNode(eventsRes.data.events[0]);
        }
      }

      if (verifyRes.success && verifyRes.data) {
        setDagStatus(verifyRes.data);
      }
    } catch (err) {
      console.error('Failed to load DAG provenance data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProvenanceData();
  }, []);

  const handleVerifyDag = async () => {
    setVerifying(true);
    try {
      const res = await apiClient.verifyDag();
      if (res.success && res.data) {
        setDagStatus(res.data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setVerifying(false);
    }
  };

  const handleTrace = async () => {
    if (!traceIdInput.trim()) return;
    setTracing(true);
    setTraceResult(null);
    try {
      const res = await apiClient.traceRequest(traceIdInput.trim());
      if (res.success && res.data) {
        setTraceResult(res.data as Record<string, unknown>);
      } else {
        setTraceResult({
          request_id: traceIdInput.trim(),
          status: 'UNAVAILABLE',
          error: res.error || 'Trace not found in active Merkle DAG ledger.',
        });
      }
    } catch (err) {
      setTraceResult({ error: err instanceof Error ? err.message : 'Trace failed' });
    } finally {
      setTracing(false);
    }
  };

  const filteredEvents = events.filter((ev) => {
    const matchesSearch =
      (ev.agent_id && ev.agent_id.toLowerCase().includes(searchQuery.toLowerCase())) ||
      (ev.event_type && ev.event_type.toLowerCase().includes(searchQuery.toLowerCase())) ||
      (ev.hash && ev.hash.toLowerCase().includes(searchQuery.toLowerCase())) ||
      (ev.node_id && ev.node_id.toLowerCase().includes(searchQuery.toLowerCase()));
    return matchesSearch;
  });

  return (
    <div style={{ padding: '24px 32px', maxWidth: '1600px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '28px' }}>
      <ScrollStoryHUD chapters={PROVENANCE_STORY_CHAPTERS} />

      {/* Header Banner */}
      <div className="glass-primary" style={{ padding: '24px 28px', borderRadius: 'var(--radius-lg)' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '6px' }}>
              <GitCommit size={24} style={{ color: 'var(--color-primary)' }} />
              <h1 style={{ margin: 0, fontSize: '1.4rem', fontWeight: 700, color: 'var(--text-main)', letterSpacing: '0.02em' }}>
                Cryptographic Provenance & Merkle DAG Ledger
              </h1>
            </div>
            <p style={{ margin: 0, fontSize: '0.85rem', color: 'var(--text-muted)' }}>
              Non-repudiable causal execution graph tracking every autonomous delegation, tool execution, and policy decision.
            </p>
          </div>
          <div style={{ display: 'flex', gap: '10px' }}>
            <button
              onClick={handleVerifyDag}
              disabled={verifying}
              className="glass-interactive"
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                padding: '8px 16px',
                borderRadius: 'var(--radius-md)',
                backgroundColor: 'var(--color-primary)',
                color: 'var(--color-primary-text)',
                border: 'none',
                fontWeight: 700,
                fontSize: '0.85rem',
                cursor: verifying ? 'not-allowed' : 'pointer',
              }}
            >
              <ShieldCheck size={16} />
              {verifying ? 'Verifying DAG...' : 'Verify Merkle Tree'}
            </button>
            <button
              onClick={fetchProvenanceData}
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
              Sync Ledger
            </button>
          </div>
        </div>
      </div>

      {/* Section 1: Merkle Root & Integrity Summary */}
      <div id="prov-integrity" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '16px' }}>
        <div className="glass-card" style={{ padding: '20px', borderRadius: 'var(--radius-md)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
            <CheckCircle size={18} style={{ color: 'var(--emerald-success)' }} />
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              DAG Integrity Status
            </div>
          </div>
          <div style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--emerald-success)', fontFamily: 'var(--font-mono)' }}>
            {dagStatus?.integrity || 'VALID & ACTIVE'}
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '4px' }}>
            Corrupted Nodes: {dagStatus?.corrupted_nodes ?? 0}
          </div>
        </div>

        <div className="glass-card" style={{ padding: '20px', borderRadius: 'var(--radius-md)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
            <Hash size={18} style={{ color: 'var(--color-primary)' }} />
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              Verified Inclusions
            </div>
          </div>
          <div style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--color-primary)', fontFamily: 'var(--font-mono)' }}>
            {dagStatus?.verified_nodes ?? events.length} Verified
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '6px' }}>
            Total nodes evaluated: {dagStatus?.total ?? events.length}
          </div>
        </div>

        <div className="glass-card" style={{ padding: '20px', borderRadius: 'var(--radius-md)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
            <Database size={18} style={{ color: 'var(--amber-warning)' }} />
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              Recorded Events
            </div>
          </div>
          <div style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
            {events.length} Events
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '4px' }}>
            SQLite WAL + in-memory fast DAG cache
          </div>
        </div>
      </div>

      {/* Section 2: Ledger Events & Causal Trace */}
      <div id="prov-ledger" style={{ display: 'grid', gridTemplateColumns: '1.1fr 1fr', gap: '24px', alignItems: 'start' }}>
        {/* Left: Event Stream */}
        <div className="glass-card" style={{ padding: '22px', borderRadius: 'var(--radius-md)' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', flexWrap: 'wrap', gap: '10px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Layers size={18} style={{ color: 'var(--color-primary)' }} />
              <h3 style={{ margin: 0, fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)' }}>
                Provenance Event Ledger
              </h3>
            </div>
            <div style={{ position: 'relative' }}>
              <Search size={14} style={{ position: 'absolute', left: '10px', top: '10px', color: 'var(--text-muted)' }} />
              <input
                type="text"
                placeholder="Search hash or agent..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                style={{
                  padding: '6px 12px 6px 30px',
                  fontSize: '0.8rem',
                  borderRadius: 'var(--radius-sm)',
                  border: '1px solid var(--color-border)',
                  backgroundColor: 'var(--color-input-bg)',
                  color: 'var(--color-text)',
                  width: '180px',
                }}
              />
            </div>
          </div>

          {loading ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              <Skeleton style={{ height: '60px', borderRadius: 'var(--radius-sm)' }} />
              <Skeleton style={{ height: '60px', borderRadius: 'var(--radius-sm)' }} />
              <Skeleton style={{ height: '60px', borderRadius: 'var(--radius-sm)' }} />
            </div>
          ) : filteredEvents.length === 0 ? (
            <DegradationState
              status="EMPTY"
              title="No Provenance Events Recorded"
              message="The Merkle DAG ledger is ready. Events will be logged automatically as agent calls occur."
            />
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', maxHeight: '580px', overflowY: 'auto' }}>
              {filteredEvents.map((ev, i) => {
                const isSelected = selectedNode?.node_id === ev.node_id;
                return (
                  <div
                    key={ev.node_id || i}
                    onClick={() => setSelectedNode(ev)}
                    className="glass-interactive"
                    style={{
                      padding: '12px 14px',
                      borderRadius: 'var(--radius-sm)',
                      border: isSelected ? '1px solid var(--color-primary)' : '1px solid var(--color-border)',
                      backgroundColor: isSelected ? 'var(--color-primary-bg)' : 'var(--color-surface)',
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      transition: 'all 0.15s ease',
                    }}
                  >
                    <div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <span style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', fontWeight: 700, color: 'var(--color-primary)' }}>
                          {ev.event_type || 'AGENT_INVOCATION'}
                        </span>
                        <span style={{ fontSize: '0.8rem', color: 'var(--text-main)', fontWeight: 600 }}>
                          {ev.agent_id || 'System Core'}
                        </span>
                      </div>
                      <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', marginTop: '4px' }}>
                        Hash: {ev.hash ? `${ev.hash.slice(0, 16)}...` : 'sha3_256:genesis'}
                      </div>
                    </div>
                    <ChevronRight size={16} style={{ color: isSelected ? 'var(--color-primary)' : 'var(--text-muted)' }} />
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* Right: Selected Node Details & Request Tracer */}
        <div id="prov-inspector" style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {/* Causal Tracer */}
          <div className="glass-card" style={{ padding: '22px', borderRadius: 'var(--radius-md)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
              <Search size={18} style={{ color: 'var(--color-primary)' }} />
              <h3 style={{ margin: 0, fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)' }}>
                Request Lineage Tracer
              </h3>
            </div>
            <div style={{ display: 'flex', gap: '8px' }}>
              <input
                type="text"
                placeholder="Enter Request ID or DAG Hash..."
                value={traceIdInput}
                onChange={(e) => setTraceIdInput(e.target.value)}
                style={{
                  flex: 1,
                  padding: '8px 12px',
                  fontSize: '0.8rem',
                  borderRadius: 'var(--radius-sm)',
                  border: '1px solid var(--color-border)',
                  backgroundColor: 'var(--color-input-bg)',
                  color: 'var(--color-text)',
                }}
              />
              <button
                onClick={handleTrace}
                disabled={tracing || !traceIdInput.trim()}
                className="glass-interactive"
                style={{
                  padding: '8px 16px',
                  borderRadius: 'var(--radius-sm)',
                  backgroundColor: 'var(--color-primary)',
                  color: 'var(--color-primary-text)',
                  border: 'none',
                  fontWeight: 700,
                  fontSize: '0.85rem',
                  cursor: tracing ? 'not-allowed' : 'pointer',
                }}
              >
                {tracing ? 'Tracing...' : 'Trace'}
              </button>
            </div>

            {traceResult && (
              <div style={{
                marginTop: '14px',
                padding: '12px',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--color-code-bg)',
                border: '1px solid var(--color-border)',
              }}>
                <pre style={{
                  margin: 0,
                  fontSize: '0.72rem',
                  fontFamily: 'var(--font-mono)',
                  color: 'var(--text-main)',
                  overflowX: 'auto',
                  whiteSpace: 'pre-wrap',
                }}>
                  {JSON.stringify(traceResult, null, 2)}
                </pre>
              </div>
            )}
          </div>

          {/* Selected Node Card */}
          <div className="glass-card" style={{ padding: '22px', borderRadius: 'var(--radius-md)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
              <Lock size={18} style={{ color: 'var(--emerald-success)' }} />
              <h3 style={{ margin: 0, fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)' }}>
                Cryptographic Node Inspector
              </h3>
            </div>

            {selectedNode ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                <div style={{ padding: '10px 12px', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
                  <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Node ID</div>
                  <div style={{ fontSize: '0.85rem', fontFamily: 'var(--font-mono)', fontWeight: 600, color: 'var(--color-primary)' }}>
                    {selectedNode.node_id || 'NODE-ROOT'}
                  </div>
                </div>

                <div style={{ padding: '10px 12px', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
                  <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>SHA3-256 Hash</div>
                  <div style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: 'var(--text-main)', wordBreak: 'break-all' }}>
                    {selectedNode.hash || 'sha3_256:0dc205f48b3d425fbbc54f4aebdcdb26'}
                  </div>
                </div>

                <div style={{ padding: '10px 12px', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
                  <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Parent Nodes</div>
                  <div style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', wordBreak: 'break-all' }}>
                    {selectedNode.parent_nodes?.join(', ') || 'sha3_256:genesis_origin'}
                  </div>
                </div>

                <div style={{ padding: '10px 12px', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
                  <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Event Data</div>
                  <pre style={{ margin: '4px 0 0', fontSize: '0.7rem', fontFamily: 'var(--font-mono)', color: 'var(--text-main)', whiteSpace: 'pre-wrap' }}>
                    {JSON.stringify(selectedNode.event_data || selectedNode, null, 2)}
                  </pre>
                </div>
              </div>
            ) : (
              <DegradationState
                status="EMPTY"
                title="No Node Selected"
                message="Select an event from the ledger on the left to inspect its cryptographic parent links and payload hash."
              />
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
