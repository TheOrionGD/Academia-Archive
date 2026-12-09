import React, { useState, useEffect, useRef } from 'react';
import { ChevronDown, ArrowUp, Compass } from 'lucide-react';

export interface StoryChapter {
  id: string;
  label: string;
  title: string;
  summary: string;
}

interface ScrollStoryHUDProps {
  chapters: StoryChapter[];
  scrollContainerRef?: React.RefObject<HTMLElement | null>;
}

export const ScrollStoryHUD: React.FC<ScrollStoryHUDProps> = ({
  chapters,
  scrollContainerRef,
}) => {
  const [activeChapterIndex, setActiveChapterIndex] = useState(0);
  const [scrollProgress, setScrollProgress] = useState(0);
  const [isExpanded, setIsExpanded] = useState(false);
  const hudRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const getTarget = () => scrollContainerRef?.current || document.querySelector('main') || window;
    const target = getTarget();

    const handleScroll = () => {
      let scrollTop = 0;
      let scrollHeight = 0;
      let clientHeight = 0;

      if (target === window) {
        scrollTop = window.scrollY;
        scrollHeight = document.documentElement.scrollHeight;
        clientHeight = window.innerHeight;
      } else {
        const el = target as HTMLElement;
        scrollTop = el.scrollTop;
        scrollHeight = el.scrollHeight;
        clientHeight = el.clientHeight;
      }

      const totalScroll = scrollHeight - clientHeight;
      const progress = totalScroll > 0 ? Math.min(100, Math.max(0, (scrollTop / totalScroll) * 100)) : 0;
      setScrollProgress(progress);

      // Determine active chapter by section positions
      let currentIdx = 0;
      chapters.forEach((ch, idx) => {
        const sectionEl = document.getElementById(ch.id);
        if (sectionEl) {
          const rect = sectionEl.getBoundingClientRect();
          if (rect.top <= 260) {
            currentIdx = idx;
          }
        }
      });
      setActiveChapterIndex(currentIdx);
    };

    if (target === window) {
      window.addEventListener('scroll', handleScroll, { passive: true });
    } else {
      (target as HTMLElement).addEventListener('scroll', handleScroll, { passive: true });
    }

    handleScroll();
    return () => {
      if (target === window) {
        window.removeEventListener('scroll', handleScroll);
      } else {
        (target as HTMLElement).removeEventListener('scroll', handleScroll);
      }
    };
  }, [chapters, scrollContainerRef]);

  const scrollToChapter = (chapterId: string) => {
    const sectionEl = document.getElementById(chapterId);
    if (sectionEl) {
      sectionEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  const scrollToTop = () => {
    const target = scrollContainerRef?.current || document.querySelector('main') || window;
    if (target === window) {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } else {
      (target as HTMLElement).scrollTo({ top: 0, behavior: 'smooth' });
    }
  };

  const scrollToNextChapter = () => {
    const nextIdx = Math.min(chapters.length - 1, activeChapterIndex + 1);
    scrollToChapter(chapters[nextIdx].id);
  };

  const activeChapter = chapters[activeChapterIndex] || chapters[0];

  return (
    <div
      ref={hudRef}
      className="scrollstory-container glass-floating"
      style={{
        position: 'sticky',
        top: 0,
        zIndex: 25,
        marginBottom: '16px',
        overflow: 'hidden',
      }}
    >
      {/* Top Hairline Scroll Progress Meter */}
      <div
        style={{
          height: '3px',
          width: '100%',
          backgroundColor: 'rgba(255, 255, 255, 0.05)',
          position: 'relative',
        }}
      >
        <div
          style={{
            height: '100%',
            width: `${scrollProgress}%`,
            background: 'linear-gradient(90deg, #00e5ff 0%, #8b5cf6 50%, #10b981 100%)',
            boxShadow: '0 0 10px rgba(0, 229, 255, 0.8)',
            transition: 'width 0.1s ease-out',
          }}
        />
      </div>

      {/* Main HUD Bar */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '8px 16px',
          gap: '12px',
        }}
      >
        {/* Left: Current Active Narrative Beat */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', minWidth: 0, flex: 1 }}>
          <div
            className="glass-status"
            style={{
              backgroundColor: 'var(--glass-status-info-bg)',
              border: '1px solid var(--glass-status-info-border)',
              color: 'var(--cyan-primary)',
              boxShadow: '0 0 10px -2px var(--cyan-glow)',
            }}
          >
            <Compass size={12} className="spin-slow" />
            <span>{activeChapter?.label || 'STORYLINE'}</span>
          </div>

          <div style={{ minWidth: 0, flex: 1 }}>
            <div
              style={{
                fontSize: '0.8rem',
                fontWeight: 700,
                color: 'var(--text-main)',
                fontFamily: 'var(--font-mono)',
              }}
              className="truncate"
              title={activeChapter?.title}
            >
              {activeChapter?.title}
            </div>
            <div
              style={{
                fontSize: '0.675rem',
                color: 'var(--text-secondary)',
              }}
              className="truncate"
              title={activeChapter?.summary}
            >
              {activeChapter?.summary}
            </div>
          </div>
        </div>

        {/* Center: Story Chapter Quick Jumper Pills */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            flexShrink: 0,
            overflowX: 'auto',
            maxWidth: '45%',
          }}
        >
          {chapters.map((ch, idx) => {
            const isActive = idx === activeChapterIndex;
            return (
              <button
                key={ch.id}
                onClick={() => scrollToChapter(ch.id)}
                className="glass-interactive"
                style={{
                  padding: '3px 8px',
                  borderRadius: 'var(--radius-xs)',
                  backgroundColor: isActive ? 'var(--glass-bg-interactive-hover)' : 'var(--glass-bg-secondary)',
                  border: isActive ? '1px solid var(--cyan-primary)' : '1px solid var(--border-subtle)',
                  color: isActive ? 'var(--cyan-primary)' : 'var(--text-muted)',
                  boxShadow: isActive ? 'inset 0 1px 0 var(--glass-highlight), var(--glow-cyan)' : 'none',
                  fontSize: '0.675rem',
                  fontFamily: 'var(--font-mono)',
                  fontWeight: isActive ? 700 : 500,
                  cursor: 'pointer',
                  whiteSpace: 'nowrap',
                  transition: 'all 0.15s ease',
                }}
                title={ch.title}
              >
                {ch.label}
              </button>
            );
          })}
        </div>

        {/* Right: Actions & Progress Badge */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexShrink: 0 }}>
          <span
            className="glass-status"
            style={{
              fontSize: '0.675rem',
              fontFamily: 'var(--font-mono)',
              color: 'var(--cyan-primary)',
              backgroundColor: 'var(--glass-status-info-bg)',
              border: '1px solid var(--glass-status-info-border)',
            }}
          >
            {Math.round(scrollProgress)}%
          </span>

          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="btn-cyber-secondary"
            style={{ padding: '3px 8px', fontSize: '0.7rem' }}
            title={isExpanded ? 'Collapse story outline' : 'Expand full security narrative'}
          >
            <span>{isExpanded ? 'Hide Map' : 'Story Map'}</span>
          </button>

          {activeChapterIndex < chapters.length - 1 && (
            <button
              onClick={scrollToNextChapter}
              className="btn-cyber-secondary"
              style={{ padding: '3px 8px', fontSize: '0.7rem' }}
              title="Proceed to next narrative milestone"
            >
              <ChevronDown size={12} />
              <span>Next</span>
            </button>
          )}

          {scrollProgress > 20 && (
            <button
              onClick={scrollToTop}
              className="btn-cyber-secondary"
              style={{ padding: '3px 6px', fontSize: '0.7rem' }}
              title="Return to top of story"
            >
              <ArrowUp size={12} />
            </button>
          )}
        </div>
      </div>

      {/* Expanded Storyline Drawer */}
      {isExpanded && (
        <div
          style={{
            padding: '12px 16px',
            borderTop: '1px solid var(--border-subtle)',
            backgroundColor: 'var(--glass-bg-secondary)',
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
            gap: '10px',
          }}
        >
          {chapters.map((ch, idx) => {
            const isCurrent = idx === activeChapterIndex;
            return (
              <div
                key={ch.id}
                onClick={() => {
                  scrollToChapter(ch.id);
                  setIsExpanded(false);
                }}
                className="glass-interactive"
                style={{
                  padding: '8px 12px',
                  borderRadius: 'var(--radius-sm)',
                  backgroundColor: isCurrent ? 'var(--glass-bg-interactive-hover)' : 'var(--glass-bg-interactive)',
                  border: isCurrent ? '1px solid var(--cyan-primary)' : '1px solid var(--border-subtle)',
                  boxShadow: isCurrent ? 'inset 0 1px 0 var(--glass-highlight), var(--glow-cyan)' : 'inset 0 1px 0 var(--glass-highlight-subtle)',
                  cursor: 'pointer',
                  transition: 'all 0.15s ease',
                }}
              >
                <div style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: isCurrent ? 'var(--cyan-primary)' : 'var(--text-muted)' }}>
                  {ch.label}
                </div>
                <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-main)', marginTop: '2px' }} className="truncate">
                  {ch.title}
                </div>
                <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', marginTop: '2px' }} className="line-clamp-2">
                  {ch.summary}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
