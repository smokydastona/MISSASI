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
  return (
    <div className={`${sizeClass} sassy-piglet sassy-mood-${mood}`} role="img" aria-label={MOOD_LABEL[mood]}>
      <img
        src={`${import.meta.env.BASE_URL}generated/assets/character/miss-sassy/miss-sassy-headphones-512.png`}
        alt=""
        aria-hidden="true"
        draggable={false}
      />
    </div>
  );
}
