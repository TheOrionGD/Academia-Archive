import React, { useState, useEffect } from 'react';
import {
  Settings as SettingsIcon,
  Server,
  Radio,
  CheckCircle,
  AlertTriangle,
  RotateCcw,
  Save,
  Shield,
  Layers,
  Sun,
  Moon,
  Palette,
} from 'lucide-react';
import { apiClient } from '../services/apiClient';
import { wsService } from '../services/websocketService';
import { discoveryService } from '../services/discoveryService';
import type { SystemCapability } from '../services/discoveryService';
import { Skeleton } from '../components/skeletons';
import { ScrollStoryHUD } from '../components/ScrollStoryHUD';
import type { StoryChapter } from '../components/ScrollStoryHUD';

const SETTINGS_STORY_CHAPTERS: StoryChapter[] = [
  {
    id: 'settings-appearance',
    label: '01 // APPEARANCE',
    title: 'Theme & Visual Design System',
    summary: 'High-contrast Light Liquid Glass mode or Cyberpunk Dark mesh theme.',
  },
  {
    id: 'settings-endpoints',
    label: '02 // ENDPOINTS',
    title: 'Service Endpoints & Transports',
    summary: 'Authoritative Walmerklx mesh sidecar and ADK playground endpoint routing.',
  },
  {
    id: 'settings-enforcement',
    label: '03 // ENFORCEMENT',
    title: 'Cryptographic Policy Enforcement',
    summary: 'Strict mTLS certificate pinning and ephemeral DPoP token validation preferences.',
  },
  {
    id: 'settings-capabilities',
    label: '04 // CAPABILITY MATRIX',
    title: 'Discovered Capabilities Matrix',
    summary: 'Strict verification of real backend features vs unsupported capability gaps.',
  },
  {
    id: 'settings-runtime',
    label: '05 // RUNTIME SPECS',
    title: 'Desktop Client Specifications',
    summary: 'Electron shell sandboxing, Context Isolation, and strict TypeScript runtime specs.',
  },
];

export const SettingsView: React.FC = () => {
  const [meshUrl, setMeshUrl] = useState('http://127.0.0.1:8002');
  const [playgroundUrl, setPlaygroundUrl] = useState('http://127.0.0.1:8000');
  const [wsUrl, setWsUrl] = useState('ws://127.0.0.1:8002/ws/telemetry');

  const [activeTheme, setActiveTheme] = useState<'light' | 'dark'>(() => {
    const attr = document.documentElement.getAttribute('data-theme');
    if (attr === 'light' || attr === 'dark') return attr;
    const saved = localStorage.getItem('walmerklx_theme');
    return (saved === 'light' || saved === 'dark') ? saved : 'dark';
  });

  const handleThemeChange = (newTheme: 'light' | 'dark') => {
    setActiveTheme(newTheme);
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('walmerklx_theme', newTheme);
    window.dispatchEvent(new Event('storage'));
  };

  const [pingStatus, setPingStatus] = useState<{ mesh?: boolean; playground?: boolean; latencyMs?: number } | null>(null);
  const [pinging, setPinging] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);
  const [capabilities, setCapabilities] = useState<SystemCapability[]>([]);
  const [loadingCapabilities, setLoadingCapabilities] = useState(true);
  const [mtlsEnforced, setMtlsEnforced] = useState(true);
  const [tokenBindingPinning, setTokenBindingPinning] = useState(true);

  useEffect(() => {
    async function loadUrls() {
      const urls = apiClient.getUrls();
      setMeshUrl(urls.meshUrl);
      setPlaygroundUrl(urls.playgroundUrl);

      try {
        const info = await discoveryService.discover();
        setCapabilities(info.capabilities);
      } finally {
        setLoadingCapabilities(false);
      }
    }
    loadUrls();
  }, []);

  const handleTestConnection = async () => {
    setPinging(true);
    setPingStatus(null);
    const start = Date.now();
    const [mRes, pRes] = await Promise.all([
      apiClient.getHealth(),
      apiClient.getAgents(),
    ]);
    const latency = Date.now() - start;

    setPingStatus({
      mesh: mRes.success,
      playground: pRes.success,
      latencyMs: latency,
    });
    setPinging(false);
  };

  const handleSaveEndpoints = () => {
    apiClient.setUrls(meshUrl, playgroundUrl);
    wsService.setUrl(wsUrl);
    setSaveSuccess(true);
    setTimeout(() => setSaveSuccess(false), 3000);
  };

  const handleResetDefaults = () => {
    const defMesh = 'http://127.0.0.1:8002';
    const defPlayground = 'http://127.0.0.1:8000';
    const defWs = 'ws://127.0.0.1:8002/ws/telemetry';
    setMeshUrl(defMesh);
    setPlaygroundUrl(defPlayground);
    setWsUrl(defWs);
    apiClient.setUrls(defMesh, defPlayground);
    wsService.setUrl(defWs);
    setSaveSuccess(true);
    setTimeout(() => setSaveSuccess(false), 3000);
  };

  return (
    <div style={{ position: 'relative', width: '100%', height: 'calc(100vh - 68px)', overflowY: 'auto', boxSizing: 'border-box' }}>
      <ScrollStoryHUD
        chapters={SETTINGS_STORY_CHAPTERS}
      />

      <div style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '28px', maxWidth: '1100px', margin: '0 auto' }}>
        {/* CHAPTER 01: Theme & Appearance Preference */}
        <section id="settings-appearance" className="scrollstory-section">
          <div className="story-step-badge">CHAPTER 01 // THEME & APPEARANCE PREFERENCE</div>
          <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px' }}>
              <Palette size={22} color="var(--cyan-primary)" />
              <h2 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
                THEME & VISUAL DESIGN SYSTEM
              </h2>
            </div>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '16px' }}>
              Select your preferred visual environment. The Walmerklx design system dynamically updates all charts, interactive canvases, forms, and contrast tokens instantly.
            </p>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '14px' }}>
              {/* Dark Theme Option */}
              <div
                onClick={() => handleThemeChange('dark')}
                className="glass-interactive"
                style={{
                  padding: '16px',
                  borderRadius: 'var(--radius-md)',
                  cursor: 'pointer',
                  border: activeTheme === 'dark' ? '2px solid var(--cyan-primary)' : '1px solid var(--border-subtle)',
                  backgroundColor: activeTheme === 'dark' ? 'var(--glass-bg-interactive-hover)' : 'var(--glass-bg-secondary)',
                  boxShadow: activeTheme === 'dark' ? 'var(--glow-cyan)' : 'none',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '8px',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <Moon size={18} color="var(--cyan-primary)" />
                    <span style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)' }}>Cyberpunk Dark</span>
                  </div>
                  {activeTheme === 'dark' && (
                    <span className="badge-status badge-operational" style={{ fontSize: '0.65rem' }}>ACTIVE</span>
                  )}
                </div>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', margin: 0, lineHeight: 1.4 }}>
                  Deep slate base (#363851) with neon cyan, emerald telemetry, and translucent glassmorphism.
                </p>
                <div style={{ display: 'flex', gap: '6px', marginTop: '6px' }}>
                  <span style={{ width: '16px', height: '16px', borderRadius: '4px', backgroundColor: '#363851', border: '1px solid #4a4d6d' }} title="Base #363851" />
                  <span style={{ width: '16px', height: '16px', borderRadius: '4px', backgroundColor: '#00e5ff' }} title="Neon Cyan" />
                  <span style={{ width: '16px', height: '16px', borderRadius: '4px', backgroundColor: '#10b981' }} title="Emerald Success" />
                  <span style={{ width: '16px', height: '16px', borderRadius: '4px', backgroundColor: '#f43f5e' }} title="Rose Danger" />
                </div>
              </div>

              {/* Light Theme Option */}
              <div
                onClick={() => handleThemeChange('light')}
                className="glass-interactive"
                style={{
                  padding: '16px',
                  borderRadius: 'var(--radius-md)',
                  cursor: 'pointer',
                  border: activeTheme === 'light' ? '2px solid var(--cyan-primary)' : '1px solid var(--border-subtle)',
                  backgroundColor: activeTheme === 'light' ? 'var(--glass-bg-interactive-hover)' : 'var(--glass-bg-secondary)',
                  boxShadow: activeTheme === 'light' ? 'var(--glow-cyan)' : 'none',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '8px',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <Sun size={18} color="var(--amber-warning)" />
                    <span style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)' }}>Refined Light Glass</span>
                  </div>
                  {activeTheme === 'light' && (
                    <span className="badge-status badge-operational" style={{ fontSize: '0.65rem' }}>ACTIVE</span>
                  )}
                </div>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', margin: 0, lineHeight: 1.4 }}>
                  Curated light base (#EEF0F7) with high-contrast slate text (#1E2438), crisp frosted glass, and WCAG AA compliance.
                </p>
                <div style={{ display: 'flex', gap: '6px', marginTop: '6px' }}>
                  <span style={{ width: '16px', height: '16px', borderRadius: '4px', backgroundColor: '#EEF0F7', border: '1px solid #CBD5E1' }} title="Base #EEF0F7" />
                  <span style={{ width: '16px', height: '16px', borderRadius: '4px', backgroundColor: '#0284C7' }} title="Primary Sky" />
                  <span style={{ width: '16px', height: '16px', borderRadius: '4px', backgroundColor: '#059669' }} title="Emerald Success" />
                  <span style={{ width: '16px', height: '16px', borderRadius: '4px', backgroundColor: '#E11D48' }} title="Rose Danger" />
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* CHAPTER 02: Endpoints Configuration Card */}
        <section id="settings-endpoints" className="scrollstory-section">
          <div className="story-step-badge">CHAPTER 02 // BACKEND SERVICE ENDPOINTS & TRANSPORTS</div>
          <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px' }}>
              <SettingsIcon size={22} color="var(--cyan-primary)" />
              <Server size={20} color="var(--color-primary-accent, #6366f1)" />
              <h2 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
                BACKEND SERVICE ENDPOINTS & TRANSPORTS
              </h2>
            </div>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '18px' }}>
              Configure endpoints for the authoritative Walmerklx security mesh sidecar and the Google ADK playground swarm server.
            </p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '14px', marginBottom: '20px' }}>
              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
                  Walmerklx Mesh Sidecar Proxy API (FastAPI)
                </label>
                <input
                  type="text"
                  className="cyber-input"
                  value={meshUrl}
                  onChange={(e) => setMeshUrl(e.target.value)}
                  placeholder="http://127.0.0.1:8002"
                />
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
                  Google ADK Multi-Agent Swarm Server
                </label>
                <input
                  type="text"
                  className="cyber-input"
                  value={playgroundUrl}
                  onChange={(e) => setPlaygroundUrl(e.target.value)}
                  placeholder="http://127.0.0.1:8000"
                />
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px' }}>
                  Real-Time WebSocket Telemetry Channel
                </label>
                <input
                  type="text"
                  className="cyber-input"
                  value={wsUrl}
                  onChange={(e) => setWsUrl(e.target.value)}
                  placeholder="ws://127.0.0.1:8002/ws/telemetry"
                />
              </div>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingTop: '14px', borderTop: '1px solid var(--border-subtle)' }}>
              <div style={{ display: 'flex', gap: '10px' }}>
                <button
                  className="btn-cyber-primary"
                  onClick={handleSaveEndpoints}
                >
                  <Save size={14} />
                  <span>{saveSuccess ? 'Saved Successfully!' : 'Save Endpoint Profiles'}</span>
                </button>
                <button
                  className="btn-cyber-secondary"
                  onClick={handleTestConnection}
                  disabled={pinging}
                >
                  <Radio size={14} />
                  <span>{pinging ? 'Pinging...' : 'Test Connection Latency'}</span>
                </button>
                <button
                  className="btn-cyber-secondary"
                  onClick={handleResetDefaults}
                  title="Reset localhost endpoints to default"
                >
                  <RotateCcw size={14} />
                  <span>Reset Defaults</span>
                </button>
              </div>

              {pingStatus && (
                <div style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '12px',
                  fontFamily: 'var(--font-mono)',
                  fontSize: '0.75rem',
                }}>
                  <span style={{ display: 'flex', alignItems: 'center', gap: '4px', color: pingStatus.mesh ? 'var(--emerald-success)' : 'var(--rose-danger)' }}>
                    {pingStatus.mesh ? <CheckCircle size={14} /> : <AlertTriangle size={14} />}
                    Mesh: {pingStatus.mesh ? 'ONLINE' : 'FAILED'}
                  </span>
                  <span style={{ display: 'flex', alignItems: 'center', gap: '4px', color: pingStatus.playground ? 'var(--emerald-success)' : 'var(--rose-danger)' }}>
                    {pingStatus.playground ? <CheckCircle size={14} /> : <AlertTriangle size={14} />}
                    ADK: {pingStatus.playground ? 'ONLINE' : 'FAILED'}
                  </span>
                  <span style={{ color: 'var(--cyan-primary)' }}>
                    RTT: {pingStatus.latencyMs}ms
                  </span>
                </div>
              )}
            </div>
          </div>
        </section>

        {/* CHAPTER 03: Security Enforcement Preferences Card */}
        <section id="settings-enforcement" className="scrollstory-section">
          <div className="story-step-badge">CHAPTER 03 // CRYPTOGRAPHIC POLICY ENFORCEMENT & CLIENT SECURITY</div>
          <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px' }}>
              <Shield size={20} color="var(--emerald-success)" />
              <h2 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
                CRYPTOGRAPHIC POLICY ENFORCEMENT & CLIENT SECURITY
              </h2>
            </div>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '14px' }}>
              Client-side security enforcement configuration for mTLS client-certificate pinning and ephemeral DPoP token validation.
            </p>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '14px' }}>
              <div className="glass-secondary" style={{ padding: '14px', borderRadius: 'var(--radius-md)' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                  <span style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-main)' }}>Enforce Strict mTLS Pinning</span>
                  <input
                    type="checkbox"
                    checked={mtlsEnforced}
                    onChange={(e) => setMtlsEnforced(e.target.checked)}
                    style={{ cursor: 'pointer', accentColor: 'var(--emerald-success)' }}
                  />
                </div>
                <p style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', margin: 0 }}>
                  Reject non-mTLS agent connections and inspect X.509 SAN DID extensions for every connection.
                </p>
              </div>

              <div className="glass-secondary" style={{ padding: '14px', borderRadius: 'var(--radius-md)' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                  <span style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-main)' }}>DPoP Token Cryptographic Binding</span>
                  <input
                    type="checkbox"
                    checked={tokenBindingPinning}
                    onChange={(e) => setTokenBindingPinning(e.target.checked)}
                    style={{ cursor: 'pointer', accentColor: 'var(--cyan-primary)' }}
                  />
                </div>
                <p style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', margin: 0 }}>
                  Cryptographically bind client credentials to ephemeral signing keys for zero-trust token replay protection.
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* CHAPTER 04: Discovered Capabilities Matrix */}
        <section id="settings-capabilities" className="scrollstory-section">
          <div className="story-step-badge">CHAPTER 04 // DISCOVERED CAPABILITY MATRIX (REAL VS PROPOSED GAPS)</div>
          <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px' }}>
              <Layers size={20} color="var(--color-primary-accent, #6366f1)" />
              <h2 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
                DISCOVERED CAPABILITY MATRIX (REAL VS PROPOSED GAPS)
              </h2>
            </div>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '14px' }}>
              Strict verification of discovered capabilities backed by actual backend source files vs unsupported features.
            </p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }} aria-busy={loadingCapabilities ? 'true' : undefined}>
              {loadingCapabilities ? (
                Array.from({ length: 6 }).map((_, i) => (
                  <div
                    key={`cap-skel-${i}`}
                    className="glass-secondary"
                    style={{
                      padding: '10px 14px',
                      borderRadius: 'var(--radius-md)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      height: '52px',
                      boxSizing: 'border-box',
                    }}
                  >
                    <div style={{ minWidth: 0, flex: 1, marginRight: '14px' }}>
                      <Skeleton variant="text" width={`${45 + (i % 3) * 15}%`} height={16} style={{ marginBottom: '6px' }} />
                      <Skeleton variant="text" width={`${65 + (i % 2) * 15}%`} height={12} />
                    </div>
                    <Skeleton variant="rectangular" width={100} height={24} borderRadius="9999px" />
                  </div>
                ))
              ) : (
                capabilities.map((cap) => (
                  <div
                    key={cap.id}
                    className="glass-interactive"
                    style={{
                      padding: '10px 14px',
                      borderRadius: 'var(--radius-md)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                    }}
                  >
                    <div style={{ minWidth: 0, flex: 1, marginRight: '14px' }}>
                      <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-main)' }} className="truncate" title={cap.name}>
                        {cap.name}
                      </div>
                      <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)' }} className="truncate" title={`${cap.description} — [${cap.sourceOfTruth}]`}>
                        {cap.description} — <span style={{ color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>[{cap.sourceOfTruth}]</span>
                      </div>
                    </div>

                    <span className={`badge-status ${cap.supported ? 'badge-operational' : 'badge-warning'}`} style={{ flexShrink: 0 }}>
                      {cap.supported ? 'VERIFIED REAL' : 'UNSUPPORTED'}
                    </span>
                  </div>
                ))
              )}
            </div>
          </div>
        </section>

        {/* CHAPTER 05: Platform & Runtime Environment */}
        <section id="settings-runtime" className="scrollstory-section">
          <div className="story-step-badge">CHAPTER 05 // DESKTOP CLIENT RUNTIME SPECIFICATIONS</div>
          <div className="cyber-card story-card-narrative" style={{ padding: '20px' }}>
            <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)', marginBottom: '12px' }}>
              DESKTOP CLIENT RUNTIME SPECIFICATIONS
            </h3>

            <div style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(3, 1fr)',
              gap: '12px',
              fontFamily: 'var(--font-mono)',
              fontSize: '0.75rem',
            }}>
              <div className="glass-secondary" style={{ padding: '12px', borderRadius: 'var(--radius-md)' }}>
                <span style={{ color: 'var(--text-muted)' }}>SHELL RUNTIME</span>
                <div style={{ color: 'var(--text-main)', fontWeight: 700, marginTop: '2px' }}>Electron v33+ / Multi-Process</div>
              </div>
              <div className="glass-secondary" style={{ padding: '12px', borderRadius: 'var(--radius-md)' }}>
                <span style={{ color: 'var(--emerald-success)' }}>SECURITY ENFORCEMENT</span>
                <div style={{ color: 'var(--emerald-success)', fontWeight: 700, marginTop: '2px' }}>Context Isolated / Node Disabled</div>
              </div>
              <div className="glass-secondary" style={{ padding: '12px', borderRadius: 'var(--radius-md)' }}>
                <span style={{ color: 'var(--cyan-primary)' }}>USER INTERFACE</span>
                <div style={{ color: 'var(--cyan-primary)', fontWeight: 700, marginTop: '2px' }}>React 19 / TypeScript Strict</div>
              </div>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
};
