import type { ReactElement } from "react";
import { useSimulationState, dispatch } from "../../core/store";

export function RadioScreen(): ReactElement {
  const state = useSimulationState();

  return (
    <section className="radio-screen" aria-labelledby="radio-title">
      <h3 id="radio-title">FM 101.7 · Demo station</h3>
      <p>Signal strength: synthetic · RDS: MISSASI DEMO</p>
      <button
        onClick={() =>
          dispatch(state.media.source === "radio" ? "media.pause" : "media.play", {
            source: "radio",
          })
        }
      >
        {state.media.source === "radio" ? "Pause radio" : "Play radio"}
      </button>
    </section>
  );
}
