/* global HTMLDivElement */

import { useRef, useState } from "react";
import type { ReactElement, PointerEvent as ReactPointerEvent } from "react";
import type { SessionState } from "../../core/types";
import { SassyAvatar } from "../SassyAvatar";
import { getRotaryFace, type RotaryContext } from "./rotaryFaces";

const CONTEXTS: readonly RotaryContext[] = ["home", "media", "radio", "navigation", "climate", "phone", "cameras", "vehicle", "lighting", "ambient", "settings", "notifications", "diagnostics", "lifecycle", "recovery"];

interface RotaryDisplayProps {
  readonly state: SessionState;
  readonly context: RotaryContext;
  readonly side?: "left" | "right";
  readonly connected?: boolean;
  readonly onContextChange: (context: RotaryContext) => void;
  readonly onRotate: (delta: number) => void;
  readonly onAction: (action: "press" | "hold" | "back") => void;
}

function nextContext(context: RotaryContext, delta: number): RotaryContext {
  const index = CONTEXTS.indexOf(context);
  return CONTEXTS[(index + delta + CONTEXTS.length) % CONTEXTS.length];
}

export function RotaryDisplay({ state, context, side = "left", connected = true, onContextChange, onRotate, onAction }: RotaryDisplayProps): ReactElement {
  const face = getRotaryFace(context, state);
  const [pressed, setPressed] = useState(false);
  const pressStartedAt = useRef(0);
  const lastAngle = useRef<number | null>(null);

  const angle = (event: ReactPointerEvent<HTMLDivElement>): number => {
    const bounds = event.currentTarget.getBoundingClientRect();
    return Math.atan2(event.clientY - (bounds.top + bounds.height / 2), event.clientX - (bounds.left + bounds.width / 2));
  };

  const rotateFromPointer = (event: ReactPointerEvent<HTMLDivElement>): void => {
    if (!pressed) return;
    const current = angle(event);
    if (lastAngle.current === null) lastAngle.current = current;
    let delta = current - lastAngle.current;
    if (delta > Math.PI) delta -= Math.PI * 2;
    if (delta < -Math.PI) delta += Math.PI * 2;
    if (Math.abs(delta) < Math.PI / 8) return;
    const detents = delta > 0 ? 1 : -1;
    lastAngle.current = current;
    onRotate(detents);
  };

  const release = (): void => {
    if (!pressed) return;
    const held = Date.now() - pressStartedAt.current >= 550;
    setPressed(false);
    lastAngle.current = null;
    onAction(held ? "hold" : "press");
  };

  if (!connected) {
    return <section className={`rotary-hardware rotary-${side}`} aria-label={`${side} rotary display`}><div className="rotary-display rotary-disconnected"><div className="rotary-face-content"><span className="rotary-label">ROTARY OFFLINE</span><strong className="rotary-value">—</strong><span className="rotary-sub">Reconnect in Engineering Lab</span></div></div><div className="rotary-caption"><strong>{side}</strong><span>disconnected</span></div></section>;
  }

  return (
    <section className={`rotary-hardware rotary-${side}`} aria-label={`${side} rotary display`}>
      <div
        className={`rotary-display rotary-face-${face.id} ${pressed ? "is-pressed" : ""}`}
        role="application"
        tabIndex={0}
        onPointerDown={(event) => {
          event.currentTarget.setPointerCapture(event.pointerId);
          setPressed(true);
          pressStartedAt.current = Date.now();
          lastAngle.current = angle(event);
        }}
        onPointerMove={rotateFromPointer}
        onPointerUp={release}
        onPointerCancel={release}
        onWheel={(event) => {
          event.preventDefault();
          onRotate(event.deltaY > 0 ? -1 : 1);
        }}
        onKeyDown={(event) => {
          if (event.key === "ArrowLeft" || event.key === "ArrowDown") onRotate(-1);
          if (event.key === "ArrowRight" || event.key === "ArrowUp") onRotate(1);
          if (event.key === "Enter" || event.key === " ") {
            event.preventDefault();
            onAction("press");
          }
          if (event.key === "Escape" || event.key === "Backspace") onAction("back");
        }}
      >
        <div className="rotary-led-ring" aria-hidden="true">
          {Array.from({ length: 12 }, (_, index) => <i key={index} style={{ transform: `rotate(${index * 30}deg)` }} />)}
        </div>
        <div className="rotary-face-content">
          <span className="rotary-label">{face.label}</span>
          <span className={`rotary-icon rotary-icon-${face.icon}`} aria-hidden="true">◈</span>
          <strong className="rotary-value">{face.value}<small>{face.unit}</small></strong>
          <span className="rotary-sub">{face.sub}</span>
          <div className={`rotary-gauge rotary-gauge-${face.gauge.kind}`} aria-label={`${face.gauge.position} of ${face.gauge.steps}`}>
            {Array.from({ length: Math.max(face.gauge.steps, 1) }, (_, index) => <i key={index} className={index < face.gauge.position ? "active" : ""} />)}
          </div>
        </div>
        <div className="rotary-mascot"><SassyAvatar mood={face.id === "recovery" ? "recovery" : "idle"} size="mini" /></div>
      </div>
      <div className="rotary-caption">
        <strong>{face.id}</strong>
        <span>{face.costume.replace("costume-", "").replaceAll("-", " ")}</span>
      </div>
      <div className="rotary-actions" aria-label={`${side} rotary controls`}>
        <button onClick={() => onContextChange(nextContext(context, -1))} aria-label="Previous rotary context">−</button>
        <button onClick={() => onAction("back")} aria-label="Rotary back">Back</button>
        <button onClick={() => onContextChange(nextContext(context, 1))} aria-label="Next rotary context">+</button>
      </div>
    </section>
  );
}
