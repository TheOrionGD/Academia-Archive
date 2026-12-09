import React from 'react';

export interface SkeletonProps {
  variant?: 'text' | 'circular' | 'rounded' | 'rectangular';
  width?: string | number;
  height?: string | number;
  borderRadius?: string | number;
  className?: string;
  style?: React.CSSProperties;
}

/**
 * Base atomic Skeleton primitive with cyber-grade shimmer and zero-layout-shift reservation.
 */
export const Skeleton: React.FC<SkeletonProps> = ({
  variant = 'text',
  width,
  height,
  borderRadius,
  className = '',
  style = {},
}) => {
  const getBorderRadius = () => {
    if (borderRadius !== undefined) return borderRadius;
    switch (variant) {
      case 'circular':
        return '50%';
      case 'rounded':
        return '8px';
      case 'rectangular':
        return '0px';
      case 'text':
      default:
        return '4px';
    }
  };

  const computedHeight = height ?? (variant === 'text' ? '1rem' : '100%');
  const computedWidth = width ?? '100%';

  return (
    <div
      aria-hidden="true"
      role="presentation"
      className={`skeleton-shimmer ${className}`.trim()}
      style={{
        width: computedWidth,
        height: computedHeight,
        borderRadius: getBorderRadius(),
        flexShrink: 0,
        ...style,
      }}
    />
  );
};

export interface SkeletonTextProps {
  lines?: number;
  gap?: number | string;
  lineHeight?: number | string;
  lastLineWidth?: string;
  className?: string;
  style?: React.CSSProperties;
}

/**
 * Multi-line skeleton text with natural typographical variations.
 */
export const SkeletonText: React.FC<SkeletonTextProps> = ({
  lines = 2,
  gap = 6,
  lineHeight = '0.85rem',
  lastLineWidth = '65%',
  className = '',
  style = {},
}) => {
  return (
    <div
      aria-hidden="true"
      role="presentation"
      style={{ display: 'flex', flexDirection: 'column', gap, width: '100%', ...style }}
      className={className}
    >
      {Array.from({ length: lines }).map((_, idx) => {
        const isLast = idx === lines - 1;
        const width = isLast && lines > 1 ? lastLineWidth : '100%';
        return (
          <Skeleton
            key={idx}
            variant="text"
            height={lineHeight}
            width={width}
          />
        );
      })}
    </div>
  );
};

export interface SkeletonAvatarProps {
  size?: number | string;
  variant?: 'circular' | 'rounded';
  style?: React.CSSProperties;
}

export const SkeletonAvatar: React.FC<SkeletonAvatarProps> = ({
  size = 40,
  variant = 'rounded',
  style = {},
}) => {
  return (
    <Skeleton
      variant={variant}
      width={size}
      height={size}
      style={{ minWidth: size, minHeight: size, ...style }}
    />
  );
};

export interface SkeletonCardProps {
  style?: React.CSSProperties;
  narrative?: boolean;
}

/**
 * Standard metric / stat card skeleton matching .cyber-card and .story-card-narrative.
 */
export const SkeletonCard: React.FC<SkeletonCardProps> = ({
  style = {},
  narrative = true,
}) => {
  return (
    <div
      aria-hidden="true"
      role="presentation"
      className={`skeleton-card ${narrative ? 'skeleton-card-narrative' : ''}`}
      style={{ display: 'flex', flexDirection: 'column', gap: '10px', minHeight: '106px', ...style }}
    >
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <Skeleton variant="text" width="45%" height="0.75rem" />
        <Skeleton variant="circular" width={18} height={18} />
      </div>
      <Skeleton variant="text" width="60%" height="1.4rem" style={{ margin: '2px 0' }} />
      <Skeleton variant="text" width="80%" height="0.7rem" />
    </div>
  );
};

export interface SkeletonTableProps {
  rows?: number;
  columns?: number;
  rowHeight?: number;
  style?: React.CSSProperties;
}

/**
 * Tabular rows skeleton matching audit and trust matrices.
 */
export const SkeletonTable: React.FC<SkeletonTableProps> = ({
  rows = 5,
  columns = 4,
  rowHeight = 44,
  style = {},
}) => {
  return (
    <div
      aria-hidden="true"
      role="presentation"
      style={{ display: 'flex', flexDirection: 'column', gap: '8px', width: '100%', ...style }}
    >
      {/* Header bar placeholder */}
      <div style={{ display: 'flex', gap: '12px', padding: '10px 14px', background: 'rgba(255, 255, 255, 0.02)', borderRadius: '6px' }}>
        {Array.from({ length: columns }).map((_, cIdx) => (
          <Skeleton key={cIdx} variant="text" width={`${Math.floor(100 / columns)}%`} height="0.75rem" />
        ))}
      </div>

      {/* Row placeholders */}
      {Array.from({ length: rows }).map((_, rIdx) => (
        <div
          key={rIdx}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            padding: '10px 14px',
            height: rowHeight,
            background: 'var(--glass-bg-secondary)',
            borderRadius: 'var(--radius-md)',
            border: '1px solid var(--skeleton-border)',
            boxShadow: 'inset 0 1px 0 var(--glass-highlight-subtle)',
            boxSizing: 'border-box',
          }}
        >
          {Array.from({ length: columns }).map((_, cIdx) => {
            const widths = ['25%', '35%', '20%', '15%'];
            const w = widths[cIdx % widths.length];
            return (
              <Skeleton
                key={cIdx}
                variant="text"
                width={w}
                height="0.8rem"
              />
            );
          })}
        </div>
      ))}
    </div>
  );
};

export interface SkeletonListProps {
  count?: number;
  itemHeight?: number;
  style?: React.CSSProperties;
}

/**
 * List item skeleton matching swarm master directory and event list items.
 */
export const SkeletonList: React.FC<SkeletonListProps> = ({
  count = 4,
  itemHeight = 92,
  style = {},
}) => {
  return (
    <div
      aria-hidden="true"
      role="presentation"
      style={{ display: 'flex', flexDirection: 'column', gap: '10px', width: '100%', ...style }}
    >
      {Array.from({ length: count }).map((_, idx) => (
        <div
          key={idx}
          style={{
            height: itemHeight,
            padding: '14px',
            background: 'var(--glass-bg-secondary)',
            borderRadius: 'var(--radius-md)',
            border: '1px solid var(--skeleton-border)',
            boxShadow: 'inset 0 1px 0 var(--glass-highlight-subtle)',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            boxSizing: 'border-box',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', width: '60%' }}>
              <Skeleton variant="rounded" width={24} height={24} />
              <Skeleton variant="text" width="70%" height="0.85rem" />
            </div>
            <Skeleton variant="rounded" width={65} height={18} />
          </div>
          <Skeleton variant="text" width="90%" height="0.7rem" />
          <div style={{ display: 'flex', justifyContent: 'space-between', paddingTop: '6px', borderTop: '1px solid rgba(255, 255, 255, 0.04)' }}>
            <Skeleton variant="text" width="40%" height="0.65rem" />
            <Skeleton variant="text" width="25%" height="0.65rem" />
          </div>
        </div>
      ))}
    </div>
  );
};

export interface SkeletonCanvasProps {
  height?: number | string;
  style?: React.CSSProperties;
}

/**
 * Visual canvas / graph placeholder matching AgentTopologyView canvas.
 */
export const SkeletonCanvas: React.FC<SkeletonCanvasProps> = ({
  height = 560,
  style = {},
}) => {
  return (
    <div
      aria-hidden="true"
      role="presentation"
      className="skeleton-shimmer"
      style={{
        width: '100%',
        height,
        borderRadius: 'var(--radius-lg)',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        position: 'relative',
        boxSizing: 'border-box',
        border: '1px solid var(--skeleton-border)',
        boxShadow: 'inset 0 1px 0 var(--glass-highlight-subtle)',
        ...style,
      }}
    >
      {/* Subtle simulated network nodes */}
      <div style={{ position: 'absolute', width: 48, height: 48, borderRadius: '50%', border: '2px solid rgba(0, 229, 255, 0.2)', top: '35%', left: '48%' }} />
      <div style={{ position: 'absolute', width: 28, height: 28, borderRadius: '50%', border: '1px solid rgba(139, 92, 246, 0.25)', top: '22%', left: '30%' }} />
      <div style={{ position: 'absolute', width: 28, height: 28, borderRadius: '50%', border: '1px solid rgba(139, 92, 246, 0.25)', top: '25%', left: '68%' }} />
      <div style={{ position: 'absolute', width: 28, height: 28, borderRadius: '50%', border: '1px solid rgba(16, 185, 129, 0.25)', top: '55%', left: '32%' }} />
      <div style={{ position: 'absolute', width: 28, height: 28, borderRadius: '50%', border: '1px solid rgba(16, 185, 129, 0.25)', top: '58%', left: '66%' }} />

      <div style={{ zIndex: 2, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '8px' }}>
        <Skeleton variant="rounded" width={220} height={18} />
        <Skeleton variant="text" width={160} height="0.75rem" />
      </div>
    </div>
  );
};

export interface SkeletonDetailPanelProps {
  style?: React.CSSProperties;
}

/**
 * Complex detail panel skeleton matching AgentRegistryView swarm details.
 */
export const SkeletonDetailPanel: React.FC<SkeletonDetailPanelProps> = ({
  style = {},
}) => {
  return (
    <div
      aria-hidden="true"
      role="presentation"
      style={{ display: 'flex', flexDirection: 'column', gap: '16px', width: '100%', ...style }}
    >
      <div className="skeleton-card skeleton-card-narrative" style={{ padding: '20px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '14px', marginBottom: '14px' }}>
          <Skeleton variant="rounded" width={48} height={48} />
          <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', flex: 1 }}>
            <Skeleton variant="text" width="40%" height="1.1rem" />
            <Skeleton variant="text" width="70%" height="0.8rem" />
          </div>
        </div>

        {/* 4-column clearance metrics */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '10px', marginTop: '12px' }}>
          {Array.from({ length: 4 }).map((_, idx) => (
            <div key={idx} style={{ padding: '10px', background: 'var(--glass-bg-secondary)', borderRadius: 'var(--radius-md)', border: '1px solid var(--skeleton-border)', boxShadow: 'inset 0 1px 0 var(--glass-highlight-subtle)' }}>
              <Skeleton variant="text" width="60%" height="0.65rem" style={{ marginBottom: '6px' }} />
              <Skeleton variant="text" width="85%" height="0.95rem" />
            </div>
          ))}
        </div>
      </div>

      {/* Subagents grid skeleton */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))', gap: '12px' }}>
        {Array.from({ length: 8 }).map((_, idx) => (
          <div
            key={idx}
            style={{
              padding: '14px',
              borderRadius: 'var(--radius-md)',
              background: 'var(--glass-bg-secondary)',
              border: '1px solid var(--skeleton-border)',
              boxShadow: 'inset 0 1px 0 var(--glass-highlight-subtle)',
              display: 'flex',
              flexDirection: 'column',
              gap: '8px',
              height: '110px',
              boxSizing: 'border-box',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <Skeleton variant="text" width="65%" height="0.85rem" />
              <Skeleton variant="rounded" width={50} height={16} />
            </div>
            <Skeleton variant="text" width="90%" height="0.75rem" />
            <Skeleton variant="text" width="50%" height="0.65rem" style={{ marginTop: 'auto' }} />
          </div>
        ))}
      </div>
    </div>
  );
};
