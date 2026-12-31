import type { ReactElement } from "react";

export type SassyMood = "idle" | "waking" | "happy" | "listening" | "navigating" | "warning" | "recovery";

interface SassyAvatarProps {
  mood?: SassyMood;
  size?: "mini" | "standard" | "large";
}

const MOOD_LABEL: Record<SassyMood, string> = {
  idle: "Simulated",
  waking: "Waking up",
  happy: "Happy!",
  listening: "Listening to music",
  navigating: "Navigating",
  warning: "Warning",
  recovery: "Recovering",
};

export function SassyAvatar({ mood = "idle", size = "mini" }: SassyAvatarProps): ReactElement {
  const sizeClass = `sassyavatar-${size}`;
  return (
    <div className={sizeClass} role="img" aria-label={MOOD_LABEL[mood]}>
      <svg viewBox="0 0 48 48" role="img" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="sassy-gradient" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="var(--missasi-accent, #ff94d3)" />
            <stop offset="1" stopColor="var(--missasi-attention, #ffc0e4)" />
          </linearGradient>
        </defs>
        <circle cx="24" cy="22" r="12" fill="url(#sassy-gradient)" />
        <ellipse cx="24" cy="18" rx="14" ry="10" fill="none" stroke="var(--missasi-surface, #0b0d15)" strokeWidth="1.8" strokeLinecap="round" />
        <rect x="11" y="16" width="26" height="20" rx="6" fill="url(#sassy-gradient)" />
        <text x="24" y="28" textAnchor="middle" fontSize="14" fontWeight="700" fill="var(--missasi-surface, #0b0d15)">{mood}</text>
      </svg>
    </div>
  );
}
