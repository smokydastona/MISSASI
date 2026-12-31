import { useId } from "react";
import type { ReactElement } from "react";

export type SassyMood = "idle" | "waking" | "happy" | "listening" | "navigating" | "warning" | "recovery";

interface SassyAvatarProps {
  mood?: SassyMood;
  size?: "mini" | "standard" | "large";
}

const MOOD_LABEL: Record<SassyMood, string> = {
  idle: "Miss Sassy is ready",
  waking: "Miss Sassy is waking up",
  happy: "Miss Sassy is happy",
  listening: "Miss Sassy is listening",
  navigating: "Miss Sassy is reading the route",
  warning: "Miss Sassy noticed a warning",
  recovery: "Miss Sassy is recovering",
};

export function SassyAvatar({ mood = "idle", size = "mini" }: SassyAvatarProps): ReactElement {
  const sizeClass = `sassyavatar-${size}`;
  const gradientId = `sassy-body-${useId().replace(/:/g, "")}`;
  const earGradientId = `sassy-ear-${useId().replace(/:/g, "")}`;
  const blink = mood === "waking" ? "sassy-eye-waking" : "";
  return (
    <div className={`${sizeClass} sassy-piglet sassy-mood-${mood}`} role="img" aria-label={MOOD_LABEL[mood]}>
      <svg viewBox="0 0 120 112" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id={gradientId} x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="var(--missasi-mascot-light, #ffd7e8)" />
            <stop offset="1" stopColor="var(--missasi-mascot, #ef83b8)" />
          </linearGradient>
          <linearGradient id={earGradientId} x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="var(--missasi-mascot, #ef83b8)" />
            <stop offset="1" stopColor="var(--missasi-mascot-deep, #b84f87)" />
          </linearGradient>
        </defs>
        <ellipse className="sassy-shadow" cx="60" cy="101" rx="34" ry="6" />
        <path className="sassy-tail" d="M98 73c14-8 18 8 7 12-8 3-8-8-1-8" fill="none" stroke={`url(#${gradientId})`} strokeWidth="6" strokeLinecap="round" />
        <ellipse className="sassy-body" cx="58" cy="70" rx="35" ry="29" fill={`url(#${gradientId})`} />
        <path className="sassy-leg" d="M36 82v13M77 82v13" fill="none" stroke="var(--missasi-mascot-deep, #b84f87)" strokeWidth="9" strokeLinecap="round" />
        <path className="sassy-ear sassy-ear-left" d="M27 35 17 12c-2-5 4-8 9-4l19 17Z" fill={`url(#${earGradientId})`} />
        <path className="sassy-ear sassy-ear-right" d="m80 25 18-18c4-4 9 1 7 6L96 38Z" fill={`url(#${earGradientId})`} />
        <ellipse className="sassy-head" cx="59" cy="48" rx="39" ry="32" fill={`url(#${gradientId})`} />
        <ellipse className="sassy-cheek" cx="31" cy="61" rx="10" ry="7" fill="var(--missasi-mascot-light, #ffd7e8)" opacity=".72" />
        <ellipse className="sassy-cheek" cx="87" cy="61" rx="10" ry="7" fill="var(--missasi-mascot-light, #ffd7e8)" opacity=".72" />
        <ellipse className="sassy-eye" cx="45" cy="43" rx="5" ry="7" fill="var(--missasi-ink, #351b39)" />
        <ellipse className={`sassy-eye ${blink}`} cx="73" cy="43" rx="5" ry="7" fill="var(--missasi-ink, #351b39)" />
        <circle cx="46.5" cy="40.5" r="1.7" fill="white" />
        <circle cx="74.5" cy="40.5" r="1.7" fill="white" />
        <ellipse className="sassy-snout" cx="59" cy="59" rx="16" ry="11" fill="var(--missasi-mascot-light, #ffd7e8)" />
        <ellipse cx="53" cy="58" rx="3" ry="4" fill="var(--missasi-ink, #351b39)" />
        <ellipse cx="65" cy="58" rx="3" ry="4" fill="var(--missasi-ink, #351b39)" />
        <path className="sassy-mouth" d={mood === "warning" ? "M53 70c4-4 8-4 12 0" : "M53 68c4 5 8 5 12 0"} fill="none" stroke="var(--missasi-ink, #351b39)" strokeWidth="2.5" strokeLinecap="round" />
        <path className="sassy-bow" d="M86 27c7-8 16-3 10 5-5 6-9 1-10-5Zm0 0c-7-8-16-3-10 5 5 6 9 1 10-5Z" fill="var(--missasi-accent, #ff94d3)" />
      </svg>
    </div>
  );
}
