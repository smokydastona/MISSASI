import { useState } from "react";
import type { ReactElement } from "react";
import { useSimulationState, dispatch } from "../../core/store";

export function MediaScreen(): ReactElement {
  const state = useSimulationState();
  const [track] = useState(state.media.track);

  return (
    <section className="media-screen" aria-labelledby="media-title">
      <h3>
        {state.media.playing ? `Playing synthetic track ${track + 1}` : "Media paused"}
      </h3>
      <p>Offline demonstration library. No third-party service is contacted.</p>
      <div className="quick-grid">
        <button
          onClick={() =>
            dispatch(state.media.playing ? "media.pause" : "media.play")
          }
        >
          {state.media.playing ? "Pause" : "Play"}
        </button>
        <button onClick={() => dispatch("media.previous")}>Previous</button>
        <button onClick={() => dispatch("media.next")}>Next</button>
      </div>
    </section>
  );
}
