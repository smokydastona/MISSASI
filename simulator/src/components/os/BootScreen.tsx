import type { ReactElement } from "react";
import { useSimulationState } from "../../core/store";

export function BootScreen(): ReactElement {
  const state = useSimulationState();

  const progress = state.lifecycle === "booting" ? state.bootProgress : 0;

  return (
    <section className="boot-screen" aria-label="MISSASI OS boot screen">
      <div className="boot-graphic" role="img" aria-hidden="true">
        <span className="boot-glow" aria-hidden="true" />
        <img
          className="boot-sassy"
          src={`${import.meta.env.BASE_URL}generated/assets/character/miss-sassy/miss-sassy-headphones-512.png`}
          alt=""
          aria-hidden="true"
          draggable={false}
        />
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
