import React from 'react';
import { RefreshCw, ShieldAlert, CheckCircle, Wifi, WifiOff, Sun, Moon } from 'lucide-react';
import type { ScreenId } from './Sidebar';

interface HeaderProps {
  currentScreen: ScreenId;
  isMeshOnline: boolean;
  isPlaygroundOnline: boolean;
  isWsConnected: boolean;
  dagIntegrity: string;
  isRefreshing: boolean;
  lastSyncTime: number;
  onRefresh: () => void;
  theme?: 'dark' | 'light';
  onToggleTheme?: () => void;
}

const SCREEN_TITLES: Record<ScreenId, { title: string; subtitle: string }> = {
  setup: { title: 'Setup & Onboarding Wizard', subtitle: 'Environment Paths, Trust Domains, Security Policies & Non-Fabrication Terms' },
  overview: { title: 'System Overview', subtitle: 'Zero-Trust Mesh Telemetry & Operational Health' },
  agents: { title: 'Agent Registry', subtitle: 'Google ADK Multi-Agent Swarms & Subagents' },
  topology: { title: 'Agent Topology', subtitle: 'Verified Agent-to-Agent Communication Graph' },
  connect: { title: 'Connection Manager', subtitle: 'Authorize Inter-Agent Channels via Zero-Trust Gateway' },
  policies: { title: 'Security Policies', subtitle: 'OPA Rego DIFC Lattice & Tool Integrity Registry' },
  identity: { title: 'Identity & Trust Matrix', subtitle: 'mTLS Certificates, SPIFFE DIDs & Bayesian Trust Engine' },
  attacks: { title: 'Adversarial Defense', subtitle: '30-Vector Red-Team Penetration Suite & Mitigation Scorecard' },
  provenance: { title: 'Provenance Ledger', subtitle: 'Cryptographic SHA3-256 Merkle DAG & Causal Lineage Trace' },
  soar: { title: 'SOAR & Quarantine', subtitle: 'Autonomous 5-Tier Mitigation Ladder & Isolated Agent Roster' },
  config: { title: 'Configuration Center', subtitle: 'Schema-Driven Control of Rate Limits, Quotas & Circuits' },
  audit: { title: 'Audit & Flight Recorder', subtitle: 'Cryptographic SHA3-256 Merkle DAG Forensic Ledger' },
  diagnostics: { title: 'System Diagnostics', subtitle: 'Shadow Agent Traps, Circuit Breakers & System Health' },
  settings: { title: 'Settings', subtitle: 'Desktop Client Preferences & Service Endpoints' },
};

export const Header: React.FC<HeaderProps> = ({
  currentScreen,
  isMeshOnline,
  isPlaygroundOnline,
  isWsConnected,
  dagIntegrity,
  isRefreshing,
  lastSyncTime,
  onRefresh,
  theme = 'dark',
  onToggleTheme,
}) => {
  const info = SCREEN_TITLES[currentScreen] || { title: 'Dashboard', subtitle: '' };

  const formatSyncTime = (timestamp: number) => {
    if (!timestamp) return 'Never';
    const date = new Date(timestamp);
    return date.toLocaleTimeString();
  };

  return (
    <header
      className="glass-primary"
      style={{
        height: '68px',
        borderRadius: 0,
        borderTop: 'none',
        borderLeft: 'none',
        borderRight: 'none',
        borderBottom: '1px solid var(--glass-border-primary)',
        boxShadow: 'inset 0 -1px 0 var(--glass-highlight-subtle), 0 4px 20px -2px rgba(0, 0, 0, 0.15)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '0 24px',
        userSelect: 'none',
        zIndex: 10,
      }}
    >
      {/* Title */}
      <div style={{ minWidth: 0, flex: '1 1 auto', marginRight: '16px' }}>
        <h1 style={{
          fontSize: '1.15rem',
          fontWeight: 700,
          color: 'var(--text-main)',
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          whiteSpace: 'nowrap',
          overflow: 'hidden',
          textOverflow: 'ellipsis',
        }}>
          {info.title}
        </h1>
        <p style={{
          fontSize: '0.75rem',
          color: 'var(--text-secondary)',
          fontFamily: 'var(--font-mono)',
          whiteSpace: 'nowrap',
          overflow: 'hidden',
          textOverflow: 'ellipsis',
        }}>
          {info.subtitle}
        </p>
      </div>

      {/* Status Badges & Controls */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexShrink: 0 }}>
        {/* WebSocket Stream Badge */}
        <div className="glass-status" style={{
          backgroundColor: isWsConnected ? 'var(--glass-status-info-bg)' : 'var(--glass-bg-secondary)',
          border: isWsConnected ? '1px solid var(--glass-status-info-border)' : '1px solid var(--border-subtle)',
          color: isWsConnected ? 'var(--cyan-primary)' : 'var(--text-muted)',
          boxShadow: isWsConnected ? '0 0 10px -2px var(--cyan-glow)' : 'none',
        }}>
          {isWsConnected ? <Wifi size={14} color="var(--cyan-primary)" /> : <WifiOff size={14} color="var(--text-muted)" />}
          <span>
            {isWsConnected ? 'LIVE TELEMETRY' : 'WS IDLE'}
          </span>
        </div>

        {/* Mesh Port 8002 */}
        <div className="glass-status" style={{
          backgroundColor: isMeshOnline ? 'var(--glass-status-op-bg)' : 'var(--glass-status-danger-bg)',
          border: isMeshOnline ? '1px solid var(--glass-status-op-border)' : '1px solid var(--glass-status-danger-border)',
          color: isMeshOnline ? 'var(--emerald-success)' : 'var(--rose-danger)',
          boxShadow: isMeshOnline ? '0 0 10px -2px var(--emerald-glow)' : '0 0 10px -2px var(--rose-glow)',
        }}>
          <span style={{
            width: '6px',
            height: '6px',
            borderRadius: '50%',
            backgroundColor: isMeshOnline ? 'var(--emerald-success)' : 'var(--rose-danger)',
          }} />
          <span>
            MESH (8002)
          </span>
        </div>

        {/* Playground Port 8000 */}
        <div className="glass-status" style={{
          backgroundColor: isPlaygroundOnline ? 'var(--glass-status-op-bg)' : 'var(--glass-status-danger-bg)',
          border: isPlaygroundOnline ? '1px solid var(--glass-status-op-border)' : '1px solid var(--glass-status-danger-border)',
          color: isPlaygroundOnline ? 'var(--emerald-success)' : 'var(--rose-danger)',
          boxShadow: isPlaygroundOnline ? '0 0 10px -2px var(--emerald-glow)' : '0 0 10px -2px var(--rose-glow)',
        }}>
          <span style={{
            width: '6px',
            height: '6px',
            borderRadius: '50%',
            backgroundColor: isPlaygroundOnline ? 'var(--emerald-success)' : 'var(--rose-danger)',
          }} />
          <span>
            ADK SWARMS (8000)
          </span>
        </div>

        {/* DAG Integrity */}
        <div className="glass-status" style={{
          backgroundColor: dagIntegrity === 'VALID' ? 'var(--glass-status-op-bg)' : 'var(--glass-status-warn-bg)',
          border: dagIntegrity === 'VALID' ? '1px solid var(--glass-status-op-border)' : '1px solid var(--glass-status-warn-border)',
          color: dagIntegrity === 'VALID' ? 'var(--emerald-success)' : 'var(--amber-warning)',
        }}>
          {dagIntegrity === 'VALID' ? <CheckCircle size={14} color="var(--emerald-success)" /> : <ShieldAlert size={14} color="var(--amber-warning)" />}
          <span>
            DAG: {dagIntegrity || 'UNKNOWN'}
          </span>
        </div>

        {/* Sync Info */}
        <div style={{
          fontSize: '0.7rem',
          fontFamily: 'var(--font-mono)',
          color: 'var(--text-muted)',
          textAlign: 'right',
        }}>
          <div>SYNC: {formatSyncTime(lastSyncTime)}</div>
        </div>

        {/* Liquid Glass Theme Toggle */}
        {onToggleTheme && (
          <button
            className="btn-cyber-secondary"
            onClick={onToggleTheme}
            title={`Switch to ${theme === 'light' ? 'Dark' : 'Light'} Liquid Glass Mode`}
            style={{ padding: '6px 10px' }}
          >
            {theme === 'light' ? <Moon size={14} /> : <Sun size={14} />}
            <span style={{ fontSize: '0.7rem' }}>{theme === 'light' ? 'DARK' : 'LIGHT'}</span>
          </button>
        )}

        {/* Refresh Button */}
        <button
          className="btn-cyber-secondary"
          onClick={onRefresh}
          disabled={isRefreshing}
          title="Refresh authoritative backend state"
          style={{ padding: '6px 12px' }}
        >
          <RefreshCw size={14} className={isRefreshing ? 'spin-anim' : ''} />
          <span>SYNC</span>
        </button>
      </div>
    </header>
  );
};
