import type { ButtonHTMLAttributes, PropsWithChildren, ReactElement } from "react";

export type ComponentState = "default" | "hovered" | "focused" | "pressed" | "selected" | "disabled" | "loading" | "empty" | "error" | "warning" | "success" | "offline" | "stale" | "unsupported" | "not-verified" | "permission-denied";

export function stateLabel(state: ComponentState): string {
  return state === "not-verified" ? "Not verified" : state === "permission-denied" ? "Permission denied" : `${state[0].toUpperCase()}${state.slice(1)}`;
}

export function GlassSurface({ children, className = "" }: PropsWithChildren<{ className?: string }>): ReactElement {
  return <section className={`glass-surface ${className}`}>{children}</section>;
}

export function StatusBadge({ state, label }: { state: ComponentState; label?: string }): ReactElement {
  return <span className={`component-state state-${state}`} role="status"><span aria-hidden="true" className="state-indicator" />{label ?? stateLabel(state)}</span>;
}

export function ActionButton({ children, busy = false, ...props }: PropsWithChildren<ButtonHTMLAttributes<HTMLButtonElement> & { busy?: boolean }>): ReactElement {
  return <button {...props} aria-busy={busy || undefined}>{busy ? <span className="button-progress" aria-hidden="true" /> : null}{children}</button>;
}

export function InfoCard({ title, children, state = "default" }: PropsWithChildren<{ title: string; state?: ComponentState }>): ReactElement {
  return <GlassSurface className={`info-card state-${state}`}><div className="info-card-heading"><h3>{title}</h3><StatusBadge state={state} /></div>{children}</GlassSurface>;
}
