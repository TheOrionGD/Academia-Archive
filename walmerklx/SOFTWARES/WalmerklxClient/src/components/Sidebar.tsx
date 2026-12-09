import React from 'react';
import {
  Server,
  Network,
  Share2,
  FileCheck2,
  KeyRound,
  Sliders,
  History,
  Activity,
  Settings as SettingsIcon,
  Radio,
  Crosshair,
  GitCommit,
  AlertOctagon,
  Sparkles,
} from 'lucide-react';

export type ScreenId =
  | 'setup'
  | 'overview'
  | 'agents'
  | 'topology'
  | 'connect'
  | 'policies'
  | 'identity'
  | 'attacks'
  | 'provenance'
  | 'soar'
  | 'config'
  | 'audit'
  | 'diagnostics'
  | 'settings';

interface SidebarProps {
  currentScreen: ScreenId;
  onSelectScreen: (screen: ScreenId) => void;
  isMeshOnline: boolean;
  quarantinedCount?: number;
}

export const Sidebar: React.FC<SidebarProps> = ({
  currentScreen,
  onSelectScreen,
  isMeshOnline,
  quarantinedCount = 0,
}) => {
  const menuItems: { id: ScreenId; label: string; icon: React.ReactNode; badge?: string }[] = [
    { id: 'setup', label: 'Setup & Onboarding', icon: <Sparkles size={18} />, badge: 'Wizard' },
    { id: 'overview', label: 'System Overview', icon: <Server size={18} /> },
    { id: 'agents', label: 'Agent Registry', icon: <Network size={18} />, badge: '8 Swarms' },
    { id: 'topology', label: 'Agent Topology', icon: <Share2 size={18} /> },
    { id: 'connect', label: 'Connection Manager', icon: <Radio size={18} /> },
    { id: 'policies', label: 'Security Policies', icon: <FileCheck2 size={18} /> },
    { id: 'identity', label: 'Identity & Trust', icon: <KeyRound size={18} /> },
    { id: 'attacks', label: 'Adversarial Defense', icon: <Crosshair size={18} />, badge: '30 Vectors' },
    { id: 'provenance', label: 'Provenance Ledger', icon: <GitCommit size={18} />, badge: 'SHA3 DAG' },
    { id: 'soar', label: 'SOAR & Quarantine', icon: <AlertOctagon size={18} />, badge: quarantinedCount > 0 ? `${quarantinedCount} ISOLATED` : undefined },
    { id: 'config', label: 'Configuration Center', icon: <Sliders size={18} />, badge: 'Schema' },
    { id: 'audit', label: 'Audit & Flight Recorder', icon: <History size={18} /> },
    { id: 'diagnostics', label: 'System Diagnostics', icon: <Activity size={18} /> },
    { id: 'settings', label: 'Settings', icon: <SettingsIcon size={18} /> },
  ];

  return (
    <aside
      className="glass-primary"
      style={{
        width: '260px',
        minWidth: '260px',
        borderRadius: 0,
        borderTop: 'none',
        borderLeft: 'none',
        borderBottom: 'none',
        borderRight: '1px solid var(--color-divider)',
        backgroundColor: 'var(--color-sidebar-bg)',
        boxShadow: 'inset -1px 0 0 var(--glass-highlight-subtle), 4px 0 24px 0 rgba(0, 0, 0, 0.12)',
        display: 'flex',
        flexDirection: 'column',
        height: '100vh',
        userSelect: 'none',
      }}
    >
      {/* Brand Header */}
      <div style={{
        padding: '20px 18px',
        borderBottom: '1px solid var(--color-divider)',
        display: 'flex',
        alignItems: 'center',
        gap: '12px',
      }}>
        <div style={{
          width: '38px',
          height: '38px',
          borderRadius: 'var(--radius-md)',
          border: '1px solid var(--color-border)',
          overflow: 'hidden',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: 'inset 0 1px 0 rgba(255, 255, 255, 0.25), 0 2px 8px rgba(0, 0, 0, 0.18)',
          backgroundColor: 'var(--color-surface)',
          flexShrink: 0,
        }}>
          <img
            src="/brand/logo.jpg"
            alt="Walmerklx Emblem"
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
            onError={(e) => {
              (e.currentTarget as HTMLElement).style.display = 'none';
            }}
          />
        </div>
        <div>
          <div style={{
            fontSize: '1.05rem',
            fontWeight: 800,
            letterSpacing: '0.05em',
            color: 'var(--text-main)',
            fontFamily: 'var(--font-mono)',
          }}>
            WALMERKLX
          </div>
          <div style={{
            fontSize: '0.65rem',
            color: 'var(--text-muted)',
            fontFamily: 'var(--font-mono)',
            textTransform: 'uppercase',
            letterSpacing: '0.06em',
          }}>
            Zero-Trust Sidecar Mesh
          </div>
        </div>
      </div>

      {/* Navigation Menu */}
      <nav style={{
        flex: 1,
        padding: '16px 10px',
        overflowY: 'auto',
        display: 'flex',
        flexDirection: 'column',
        gap: '4px',
      }}>
        {menuItems.map((item) => {
          const isActive = currentScreen === item.id;
          return (
            <button
              key={item.id}
              onClick={() => onSelectScreen(item.id)}
              className="glass-interactive"
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '10px 12px',
                borderRadius: 'var(--radius-md)',
                border: isActive ? '1px solid var(--color-primary)' : '1px solid transparent',
                backgroundColor: isActive ? 'var(--color-sidebar-active)' : 'transparent',
                color: isActive ? 'var(--color-primary)' : 'var(--color-text)',
                boxShadow: isActive ? 'inset 0 1px 0 var(--glass-highlight), 0 2px 8px -2px rgba(0, 0, 0, 0.12)' : 'none',
                cursor: 'pointer',
                transition: 'all 0.18s ease',
                textAlign: 'left',
                width: '100%',
              }}
              onMouseEnter={(e) => {
                if (!isActive) {
                  e.currentTarget.style.backgroundColor = 'var(--color-sidebar-active)';
                  e.currentTarget.style.color = 'var(--color-text)';
                }
              }}
              onMouseLeave={(e) => {
                if (!isActive) {
                  e.currentTarget.style.backgroundColor = 'transparent';
                  e.currentTarget.style.color = 'var(--color-text-muted)';
                }
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px', minWidth: 0, flex: 1, marginRight: '6px' }}>
                <span style={{ color: isActive ? 'var(--color-primary)' : 'var(--color-text-muted)', flexShrink: 0 }}>
                  {item.icon}
                </span>
                <span style={{
                  fontSize: '0.85rem',
                  fontWeight: isActive ? 600 : 500,
                  whiteSpace: 'nowrap',
                  overflow: 'hidden',
                  textOverflow: 'ellipsis',
                }}>
                  {item.label}
                </span>
              </div>
              {item.badge && (
                <span className="glass-status" style={{
                  fontSize: '0.65rem',
                  fontFamily: 'var(--font-mono)',
                  padding: '2px 6px',
                  borderRadius: 'var(--radius-xs)',
                  backgroundColor: item.id === 'diagnostics' && quarantinedCount > 0
                    ? 'var(--glass-status-danger-bg)'
                    : 'var(--color-secondary-bg)',
                  color: item.id === 'diagnostics' && quarantinedCount > 0 ? 'var(--color-accent)' : 'var(--color-text-muted)',
                  border: item.id === 'diagnostics' && quarantinedCount > 0 ? '1px solid var(--color-accent)' : '1px solid var(--color-border)',
                  boxShadow: item.id === 'diagnostics' && quarantinedCount > 0 ? '0 0 8px -2px var(--rose-glow)' : 'none',
                  flexShrink: 0,
                  whiteSpace: 'nowrap',
                }}>
                  {item.badge}
                </span>
              )}
            </button>
          );
        })}
      </nav>

      {/* Backend Status Footer */}
      <div style={{
        padding: '14px 16px',
        borderTop: '1px solid var(--color-divider)',
        backgroundColor: 'var(--color-sidebar-bg)',
        boxShadow: 'inset 0 1px 0 var(--glass-highlight-subtle)',
      }}>
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span style={{
              width: '8px',
              height: '8px',
              borderRadius: '50%',
              backgroundColor: isMeshOnline ? 'var(--emerald-success)' : 'var(--rose-danger)',
              boxShadow: isMeshOnline ? '0 0 10px var(--emerald-glow)' : '0 0 10px var(--rose-glow)',
            }} />
            <span style={{
              fontSize: '0.75rem',
              fontFamily: 'var(--font-mono)',
              color: isMeshOnline ? 'var(--emerald-success)' : 'var(--rose-danger)',
              fontWeight: 600,
            }}>
              {isMeshOnline ? 'MESH ACTIVE (8002)' : 'MESH OFFLINE'}
            </span>
          </div>
          <span style={{
            fontSize: '0.65rem',
            fontFamily: 'var(--font-mono)',
            color: 'var(--text-muted)',
          }}>
            v2.0.0
          </span>
        </div>
      </div>
    </aside>
  );
};
