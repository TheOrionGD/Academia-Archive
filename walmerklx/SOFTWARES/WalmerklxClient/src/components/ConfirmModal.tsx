import React from 'react';
import { AlertTriangle, X } from 'lucide-react';

interface ConfirmModalProps {
  isOpen: boolean;
  title: string;
  description: string;
  confirmLabel?: string;
  isDanger?: boolean;
  onConfirm: () => void;
  onCancel: () => void;
}

export const ConfirmModal: React.FC<ConfirmModalProps> = ({
  isOpen,
  title,
  description,
  confirmLabel = 'Confirm Action',
  isDanger = false,
  onConfirm,
  onCancel,
}) => {
  if (!isOpen) return null;

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      backgroundColor: 'rgba(0, 0, 0, 0.65)',
      backdropFilter: 'blur(12px)',
      WebkitBackdropFilter: 'blur(12px)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 1000,
    }}>
      <div
        className="glass-overlay"
        style={{
          border: `1px solid ${isDanger ? 'var(--rose-danger)' : 'var(--cyan-primary)'}`,
          boxShadow: `inset 0 1px 0 var(--glass-highlight), ${isDanger ? 'var(--glow-accent)' : 'var(--glow-cyan)'}, var(--glass-shadow-overlay)`,
          borderRadius: 'var(--radius-xl)',
          padding: '24px',
          maxWidth: '480px',
          width: '90%',
        }}
      >
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          marginBottom: '16px',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <AlertTriangle size={22} color={isDanger ? 'var(--rose-danger)' : 'var(--cyan-primary)'} />
            <h3 style={{
              fontSize: '1rem',
              fontWeight: 700,
              color: 'var(--text-main)',
              fontFamily: 'var(--font-mono)',
            }}>
              {title}
            </h3>
          </div>
          <button
            onClick={onCancel}
            style={{
              background: 'none',
              border: 'none',
              color: 'var(--text-muted)',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              padding: '4px',
              borderRadius: 'var(--radius-xs)',
              transition: 'color 0.15s ease',
            }}
            aria-label="Close modal"
          >
            <X size={18} />
          </button>
        </div>

        <p style={{
          fontSize: '0.85rem',
          color: 'var(--text-secondary)',
          lineHeight: 1.6,
          marginBottom: '24px',
        }}>
          {description}
        </p>

        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '12px' }}>
          <button
            className="btn-cyber-secondary"
            onClick={onCancel}
          >
            Cancel
          </button>
          <button
            className={isDanger ? 'btn-cyber-danger' : 'btn-cyber-primary'}
            onClick={onConfirm}
          >
            {confirmLabel}
          </button>
        </div>
      </div>
    </div>
  );
};
