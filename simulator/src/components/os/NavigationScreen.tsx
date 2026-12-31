import type { ReactElement } from "react";
import { useSimulationState, dispatch } from "../../core/store";

export function NavigationScreen(): ReactElement {
  const state = useSimulationState();
  const tab = state.navigation.status;

  return (
    <section className="navigation-screen" aria-labelledby="nav-title">
      <h3 id="nav-title">{tab[0].toUpperCase() + tab.slice(1)}</h3>
      <p>
        {"Synthetic route · 12.4 km remaining · ETA unavailable by design."}
      </p>
      <div className="quick-grid">
        <button
          onClick={() => dispatch("navigation.cancel", { destination: "Demo overlook" })}
          disabled={state.navigation.status !== "navigating"}
        >
          Cancel route
        </button>
        <button
          onClick={() => dispatch("navigation.start", { destination: "Demo overlook" })}
          disabled={state.navigation.status === "navigating"}
        >
          Start route
        </button>
      </div>
    </section>
  );
}
