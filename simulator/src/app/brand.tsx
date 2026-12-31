import type { ReactElement } from "react";

export function BrandMark({ compact = false }: { compact?: boolean }): ReactElement {
  return (
    <span className={`brand-mark ${compact ? "brand-mark-compact" : ""}`} aria-label="MISSASI">
      <svg viewBox="0 0 48 48" role="img" aria-hidden="true">
        <defs>
          <linearGradient id="missasi-brand-gradient" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="var(--missasi-accent, #ff94d3)" />
            <stop offset="1" stopColor="var(--missasi-attention, #ffc0e4)" />
          </linearGradient>
        </defs>
        <path
          d="M10 34c0-8 5-13 10-13 2 0 4 .6 5.5 1.8C27 17 32 13 38 13c1.8 0 3.4.4 4.8 1.2-1.8 2.6-2.8 5.4-2.8 8.8 0 7.7-6.2 14-14 14H10Z"
          fill="url(#missasi-brand-gradient)"
        />
        <circle cx="27.5" cy="22" r="1.4" fill="var(--missasi-surface, #0b0d15)" />
        <circle cx="33.5" cy="21" r="1.4" fill="var(--missasi-surface, #0b0d15)" />
        <path d="M28.5 26c1.8 1.1 3.6 1.1 5.2 0" fill="none" stroke="var(--missasi-surface, #0b0d15)" strokeWidth="1.4" strokeLinecap="round" />
        <path d="M12 27c-2.8 0-5-1.8-5.6-4.4 2.8-.4 5.2.9 6.3 3" fill="url(#missasi-brand-gradient)" opacity=".7" />
      </svg>
    </span>
  );
}

export function BrandLockup({ compact = false }: { compact?: boolean }): ReactElement {
  return (
    <span className={`brand-lockup ${compact ? "compact" : ""}`}>
      <BrandMark compact={compact} />
      <span>
        <strong>MISSASI</strong>
        {!compact && <small>SassyGlass OS</small>}
      </span>
    </span>
  );
}
