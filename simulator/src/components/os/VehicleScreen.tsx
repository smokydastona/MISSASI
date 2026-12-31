import type { ReactElement } from "react";
import { useSimulationState, dispatch } from "../../core/store";

export function VehicleScreen(): ReactElement {
  const state = useSimulationState();

  return (
    <section className="vehicle-screen" aria-labelledby="vehicle-title">
      <h3>Vehicle state</h3>
      <p>
        {`Speed ${state.vehicle.speedKph} km/h · gear ${state.vehicle.gear} · battery ${state.vehicle.batteryVoltage.toFixed(1)} V`}
      </p>
      <button
        onClick={() =>
          dispatch("vehicle.gear", {
            gear: state.vehicle.gear === "reverse" ? "park" : "reverse",
          })
        }
        disabled={state.lifecycle !== "ready"}
      >
        {state.vehicle.gear === "reverse" ? "Exit reverse" : "Select reverse"}
      </button>
    </section>
  );
}
