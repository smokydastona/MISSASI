import type { ReactElement } from "react";
import { useSimulationState } from "../../core/store";
import { SassyAvatar } from "../SassyAvatar";

export function BootScreen(): ReactElement {
  const state = useSimulationState();

  const progress = state.lifecycle === "booting" ? state.bootProgress : 0;

  return (
    <section className="boot-screen" aria-label="MISSASI OS boot screen">
      <div className="boot-graphic" role="img" aria-hidden="true">
        <span className="boot-glow" aria-hidden="true" />
        <SassyAvatar mood={state.lifecycle === "booting" ? "waking" : "idle"} size="large" />
      </div>
      <h2 className="boot-title">
        {state.lifecycle === "ready"
          ? "Ready for the road."
          : state.lifecycle === "booting"
          ? `MISSASI is booting… ${progress}%`
          : state.lifecycle === "standby"
          ? "Standby"
          : state.lifecycle === "sleeping"
          ? "Asleep"
          : state.lifecycle === "safe-mode"
          ? "Safe mode"
          : state.lifecycle === "failed"
          ? "System failure"
          : "MISSASI OS"}
      </h2>
      <div className="boot-progress">
        <span className="boot-bar-track" />
        <span className="boot-bar-fill" />
      </div>
      <p className="boot-copy">Synthetic preview — no vehicle hardware connected.</p>
    </section>
  );
}
