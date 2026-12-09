import React from 'react';
import { AlertCircle, Database, WifiOff, Clock, ShieldX } from 'lucide-react';
import type { DegradationStatus } from '../types';

interface DegradationStateProps {
  status: DegradationStatus;
  title?: string;
  message?: string;
  onRetry?: () => void;
  timestamp?: number;
}

export const DegradationState: React.FC<DegradationStateProps> = ({
  status,
  title,
  message,
  onRetry,
  timestamp,
}) => {
  const configs: Record<DegradationStatus, { icon: React.ReactNode; color: string; defaultTitle: string; defaultMsg: string }> = {
    EMPTY: {
      icon: <Database size={36} color="var(--text-muted)" />,
      color: 'var(--text-muted)',
      defaultTitle: 'No Records Found',
      defaultMsg: 'Valid query completed successfully. The authoritative backend returned zero matching entries.',
    },
    UNAVAILABLE: {
      icon: <AlertCircle size={36} color="var(--rose-danger)" />,
      color: 'var(--rose-danger)',
      defaultTitle: 'Service Unavailable',
      defaultMsg: 'Target Walmerklx security service is offline or unreachable on configured port.',
    },
    STALE: {
      icon: <Clock size={36} color="var(--amber-warning)" />,
      color: 'var(--amber-warning)',
      defaultTitle: 'Stale Cached Data',
      defaultMsg: `Displaying last-known valid backend state${timestamp ? ' from ' + new Date(timestamp).toLocaleTimeString() : ''}. Live update in progress.`,
    },
    DISCONNECTED: {
      icon: <WifiOff size={36} color="var(--rose-danger)" />,
      color: 'var(--rose-danger)',
      defaultTitle: 'Backend Transport Disconnected',
      defaultMsg: 'Network connection to Walmerklx Mesh Sidecar (Port 8002) is closed.',
    },
    UNVERIFIED: {
      icon: <ShieldX size={36} color="var(--amber-warning)" />,
      color: 'var(--amber-warning)',
      defaultTitle: 'Unverified Data State',
      defaultMsg: 'Payload received without verified cryptographic signature from the Walmerklx Root CA.',
    },
  };

  const current = configs[status] || configs.EMPTY;

  return (
    <div
      className="glass-secondary"
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '48px 24px',
        border: '1px dashed var(--border-subtle)',
        borderRadius: 'var(--radius-lg)',
        textAlign: 'center',
        margin: '16px 0',
      }}
    >
      <div style={{ marginBottom: '14px' }}>
        {current.icon}
      </div>
      <div style={{
        fontSize: '0.95rem',
        fontWeight: 700,
        color: current.color,
        fontFamily: 'var(--font-mono)',
        marginBottom: '6px',
        letterSpacing: '0.04em',
      }}>
        [{status}] {title || current.defaultTitle}
      </div>
      <p style={{
        fontSize: '0.8rem',
        color: 'var(--text-secondary)',
        maxWidth: '480px',
        lineHeight: 1.5,
        marginBottom: onRetry ? '16px' : '0',
      }}>
        {message || current.defaultMsg}
      </p>
      {onRetry && (
        <button
          className="btn-cyber-secondary"
          onClick={onRetry}
          style={{ marginTop: '8px' }}
        >
          Retry Backend Query
        </button>
      )}
    </div>
  );
};
