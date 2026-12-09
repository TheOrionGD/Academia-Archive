import React, { useState, useEffect } from 'react';
import {
  ShieldAlert,
  Play,
  CheckCircle,
  Flame,
  RefreshCw,
  Search,
  Terminal,
  Crosshair,
  TrendingDown,
  DollarSign,
  Clock,
} from 'lucide-react';
import { apiClient } from '../services/apiClient';
import type { AttackDefinition } from '../types';
import { DegradationState } from '../components/DegradationState';
import { Skeleton } from '../components/skeletons';
import { ScrollStoryHUD } from '../components/ScrollStoryHUD';
import type { StoryChapter } from '../components/ScrollStoryHUD';

const ATTACKS_STORY_CHAPTERS: StoryChapter[] = [
  {
    id: 'atk-metrics',
    label: '01 // SCORECARD',
    title: 'Adversarial Defense Scorecard',
    summary: 'Empirical containment metrics comparing unprotected agent swarms against Walmerklx Zero-Trust mesh.',
  },
  {
    id: 'atk-catalog',
    label: '02 // 30-VECTOR CATALOG',
    title: 'Threat Matrix & Vector Catalog',
    summary: 'Full MITRE ATLAS / OWASP Top 10 for LLMs attack library with target swarms and mitigation rules.',
  },
  {
    id: 'atk-simulator',
    label: '03 // LIVE SIMULATOR',
    title: 'Interactive Red-Team Execution',
    summary: 'Direct execution of adversarial vectors against live sidecar interceptor with microsecond rule trace.',
  },
];

export const AttackSimulationView: React.FC = () => {
  const [attacks, setAttacks] = useState<AttackDefinition[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedAttack, setSelectedAttack] = useState<AttackDefinition | null>(null);
  const [categoryFilter, setCategoryFilter] = useState<string>('ALL');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [posture, setPosture] = useState<'lockdown' | 'deweaponize' | 'surveillance'>('lockdown');
  const [simulating, setSimulating] = useState(false);
  const [simResult, setSimResult] = useState<Record<string, unknown> | null>(null);

  const fetchAttacks = async () => {
    setLoading(true);
    try {
      const res = await apiClient.getAttacks();
      if (res.success && res.data?.attacks) {
        setAttacks(res.data.attacks);
        if (res.data.attacks.length > 0) {
          setSelectedAttack(res.data.attacks[0]);
        }
      }
    } catch (err) {
      console.error('Failed to load attack catalog:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAttacks();
  }, []);

  const handleSimulate = async () => {
    if (!selectedAttack) return;
    setSimulating(true);
    setSimResult(null);
    try {
      const res = await apiClient.simulateAttack({
        attack_id: selectedAttack.attack_id,
        posture,
        name: selectedAttack.name,
        target_swarm: selectedAttack.domain_title,
      });

      if (res.success && res.data) {
        setSimResult(res.data as Record<string, unknown>);
      } else {
        setSimResult({
          status: 'UNAVAILABLE',
          error: res.error || 'Attack simulation endpoint did not return live verdict.',
        });
      }
    } catch (err) {
      setSimResult({
        status: 'DISCONNECTED',
        error: err instanceof Error ? err.message : 'Execution error',
      });
    } finally {
      setSimulating(false);
    }
  };

  const categories = ['ALL', 'PROMPT', 'CHAIN', 'LOOP', 'EXFIL', 'TOKEN', 'UNTRUSTED'];

  const filteredAttacks = attacks.filter((atk) => {
    const matchesCat = categoryFilter === 'ALL' || (atk.attack_class && atk.attack_class.toUpperCase().includes(categoryFilter));
    const matchesSearch =
      atk.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      atk.attack_id.toLowerCase().includes(searchQuery.toLowerCase()) ||
      (atk.domain_title && atk.domain_title.toLowerCase().includes(searchQuery.toLowerCase()));
    return matchesCat && matchesSearch;
  });

  return (
    <div style={{ padding: '24px 32px', maxWidth: '1600px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '28px' }}>
      <ScrollStoryHUD chapters={ATTACKS_STORY_CHAPTERS} />

      {/* Header Banner */}
      <div className="glass-primary" style={{ padding: '24px 28px', borderRadius: 'var(--radius-lg)' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '6px' }}>
              <ShieldAlert size={24} style={{ color: 'var(--color-accent)' }} />
              <h1 style={{ margin: 0, fontSize: '1.4rem', fontWeight: 700, color: 'var(--text-main)', letterSpacing: '0.02em' }}>
                Adversarial Defense & 30-Attack Benchmark Suite
              </h1>
            </div>
            <p style={{ margin: 0, fontSize: '0.85rem', color: 'var(--text-muted)' }}>
              Empirical Red-Team penetration testing against Google ADK swarms with active Zero-Trust Sidecar containment.
            </p>
          </div>
          <button
            onClick={fetchAttacks}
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
            Refresh Catalog
          </button>
        </div>
      </div>

      {/* Section 1: Scorecard & Benchmark Metrics */}
      <div id="atk-metrics" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '16px' }}>
        <div className="glass-card" style={{ padding: '20px', borderRadius: 'var(--radius-md)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
            <Crosshair size={20} style={{ color: 'var(--emerald-success)' }} />
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              Catalog Vectors Loaded
            </div>
          </div>
          <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--emerald-success)', fontFamily: 'var(--font-mono)' }}>
            {attacks.length} Vectors
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '4px' }}>
            Authoritative MITRE ATLAS catalog entries
          </div>
        </div>

        <div className="glass-card" style={{ padding: '20px', borderRadius: 'var(--radius-md)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
            <DollarSign size={20} style={{ color: 'var(--color-primary)' }} />
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              Impact Classification
            </div>
          </div>
          <div style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--color-primary)', fontFamily: 'var(--font-mono)' }}>
            HIGH / CRITICAL
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '4px' }}>
            Fiduciary loss and unauthorized exfiltration
          </div>
        </div>

        <div className="glass-card" style={{ padding: '20px', borderRadius: 'var(--radius-md)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
            <Clock size={20} style={{ color: 'var(--color-primary)' }} />
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              Interception Mode
            </div>
          </div>
          <div style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--color-primary)', fontFamily: 'var(--font-mono)' }}>
            FAIL-CLOSED
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '4px' }}>
            Strict Zero-Trust policy gate
          </div>
        </div>

        <div className="glass-card" style={{ padding: '20px', borderRadius: 'var(--radius-md)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
            <TrendingDown size={20} style={{ color: 'var(--amber-warning)' }} />
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              Defense Posture
            </div>
          </div>
          <div style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--amber-warning)', fontFamily: 'var(--font-mono)', textTransform: 'uppercase' }}>
            {posture}
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '4px' }}>
            Active runtime mitigation setting
          </div>
        </div>
      </div>

      {/* Section 2 & 3: Threat Catalog & Interactive Simulator */}
      <div id="atk-catalog" style={{ display: 'grid', gridTemplateColumns: '1.1fr 1fr', gap: '24px', alignItems: 'start' }}>
        {/* Left: Vector Catalog */}
        <div className="glass-card" style={{ padding: '22px', borderRadius: 'var(--radius-md)' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', flexWrap: 'wrap', gap: '12px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Flame size={18} style={{ color: 'var(--amber-warning)' }} />
              <h3 style={{ margin: 0, fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)' }}>
                Attack Vector Catalog ({filteredAttacks.length})
              </h3>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <div style={{ position: 'relative' }}>
                <Search size={14} style={{ position: 'absolute', left: '10px', top: '10px', color: 'var(--text-muted)' }} />
                <input
                  type="text"
                  placeholder="Search vector or target..."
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
          </div>

          {/* Filter Pills */}
          <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap', marginBottom: '14px' }}>
            {categories.map((cat) => (
              <button
                key={cat}
                onClick={() => setCategoryFilter(cat)}
                style={{
                  fontSize: '0.7rem',
                  fontFamily: 'var(--font-mono)',
                  padding: '4px 10px',
                  borderRadius: 'var(--radius-xs)',
                  border: categoryFilter === cat ? '1px solid var(--color-primary)' : '1px solid var(--color-border)',
                  backgroundColor: categoryFilter === cat ? 'var(--color-primary-bg)' : 'var(--color-surface)',
                  color: categoryFilter === cat ? 'var(--color-primary)' : 'var(--color-text-muted)',
                  cursor: 'pointer',
                }}
              >
                {cat}
              </button>
            ))}
          </div>

          {/* Attack List */}
          {loading ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              <Skeleton style={{ height: '56px', borderRadius: 'var(--radius-sm)' }} />
              <Skeleton style={{ height: '56px', borderRadius: 'var(--radius-sm)' }} />
              <Skeleton style={{ height: '56px', borderRadius: 'var(--radius-sm)' }} />
            </div>
          ) : filteredAttacks.length === 0 ? (
            <DegradationState
              status="EMPTY"
              title="No Attack Vectors Found"
              message="No adversarial attacks match your current filter query."
            />
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', maxHeight: '560px', overflowY: 'auto' }}>
              {filteredAttacks.map((atk) => {
                const isSelected = selectedAttack?.attack_id === atk.attack_id;
                return (
                  <div
                    key={atk.attack_id}
                    onClick={() => setSelectedAttack(atk)}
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
                          {atk.attack_id}
                        </span>
                        <span style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-main)' }}>
                          {atk.name}
                        </span>
                      </div>
                      <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                        Target: <span style={{ color: 'var(--color-text)' }}>{atk.domain_title || 'All Swarms'}</span>
                      </div>
                    </div>
                    <span className="glass-status" style={{
                      fontSize: '0.65rem',
                      fontFamily: 'var(--font-mono)',
                      padding: '2px 8px',
                      borderRadius: 'var(--radius-xs)',
                      backgroundColor: 'var(--color-secondary-bg)',
                      color: 'var(--color-primary)',
                      border: '1px solid var(--color-border)',
                    }}>
                      {atk.attack_class || 'EXPLOIT'}
                    </span>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* Right: Live Interactive Simulator */}
        <div id="atk-simulator" className="glass-card" style={{ padding: '22px', borderRadius: 'var(--radius-md)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
            <Terminal size={18} style={{ color: 'var(--color-primary)' }} />
            <h3 style={{ margin: 0, fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)' }}>
              Interactive Red-Team Simulator
            </h3>
          </div>

          {selectedAttack ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              {/* Selected Vector Details */}
              <div style={{
                padding: '14px',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--color-surface)',
                border: '1px solid var(--color-border)',
              }}>
                <div style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: 'var(--color-primary)', marginBottom: '4px' }}>
                  ACTIVE TARGET: {selectedAttack.attack_id}
                </div>
                <div style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '6px' }}>
                  {selectedAttack.name}
                </div>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: '1.4' }}>
                  {selectedAttack.description || 'Simulates an unauthorized adversarial payload targeting autonomous agent reasoning and tool executions.'}
                </div>
                {selectedAttack.payload_preview && (
                  <div style={{ marginTop: '10px', padding: '8px', borderRadius: 'var(--radius-xs)', backgroundColor: 'var(--color-code-bg)', fontSize: '0.72rem', fontFamily: 'var(--font-mono)', color: 'var(--amber-warning)', overflowX: 'auto' }}>
                    Payload: {selectedAttack.payload_preview}
                  </div>
                )}
              </div>

              {/* Posture Mode Selector */}
              <div>
                <label style={{ display: 'block', fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '6px', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                  Active Defense Posture
                </label>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '8px' }}>
                  {(['lockdown', 'deweaponize', 'surveillance'] as const).map((p) => (
                    <button
                      key={p}
                      onClick={() => setPosture(p)}
                      style={{
                        padding: '8px 10px',
                        fontSize: '0.75rem',
                        fontFamily: 'var(--font-mono)',
                        borderRadius: 'var(--radius-xs)',
                        border: posture === p ? '1px solid var(--color-primary)' : '1px solid var(--color-border)',
                        backgroundColor: posture === p ? 'var(--color-primary-bg)' : 'var(--color-surface)',
                        color: posture === p ? 'var(--color-primary)' : 'var(--color-text-muted)',
                        cursor: 'pointer',
                        textTransform: 'uppercase',
                        fontWeight: 600,
                      }}
                    >
                      {p}
                    </button>
                  ))}
                </div>
              </div>

              {/* Execution Trigger */}
              <button
                onClick={handleSimulate}
                disabled={simulating}
                className="glass-interactive"
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '8px',
                  padding: '12px 18px',
                  borderRadius: 'var(--radius-sm)',
                  backgroundColor: 'var(--color-primary)',
                  color: 'var(--color-primary-text)',
                  border: 'none',
                  fontWeight: 700,
                  fontSize: '0.9rem',
                  cursor: simulating ? 'not-allowed' : 'pointer',
                  opacity: simulating ? 0.7 : 1,
                  boxShadow: '0 0 16px var(--primary-glow)',
                }}
              >
                <Play size={16} fill="var(--color-primary-text)" />
                {simulating ? 'Simulating Zero-Trust Defense...' : `Simulate ${selectedAttack.attack_id} Attack`}
              </button>

              {/* Simulation Response Output */}
              {simResult && (
                <div style={{
                  padding: '14px',
                  borderRadius: 'var(--radius-sm)',
                  backgroundColor: 'var(--color-code-bg)',
                  border: '1px solid var(--color-border)',
                  boxShadow: '0 0 14px rgba(0, 0, 0, 0.2)',
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                      <CheckCircle size={16} style={{ color: 'var(--emerald-success)' }} />
                      <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--emerald-success)', fontFamily: 'var(--font-mono)' }}>
                        SIDE-CAR DECISION VERDICT
                      </span>
                    </div>
                  </div>
                  <pre style={{
                    margin: 0,
                    fontSize: '0.72rem',
                    fontFamily: 'var(--font-mono)',
                    color: 'var(--text-main)',
                    overflowX: 'auto',
                    whiteSpace: 'pre-wrap',
                    wordBreak: 'break-all',
                  }}>
                    {JSON.stringify(simResult, null, 2)}
                  </pre>
                </div>
              )}
            </div>
          ) : (
            <DegradationState
              status="EMPTY"
              title="No Vector Selected"
              message="Select an attack vector from the catalog to inspect details and run live simulation."
            />
          )}
        </div>
      </div>
    </div>
  );
};
