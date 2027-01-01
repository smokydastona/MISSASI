import type { ReactElement } from "react";

export function BrandMark({ compact = false }: { compact?: boolean }): ReactElement {
  return (
    <span className={`brand-mark ${compact ? "brand-mark-compact" : ""}`} aria-label="MISSASI">
      <img
        src={`${import.meta.env.BASE_URL}generated/assets/character/miss-sassy/miss-sassy-headphones-512.png`}
        alt=""
        aria-hidden="true"
        draggable={false}
      />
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
