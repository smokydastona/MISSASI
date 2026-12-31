import type { ReactElement } from "react";
import { useSimulationState, dispatch } from "../../core/store";

export function PhoneScreen(): ReactElement {
  const state = useSimulationState();

  return (
    <section className="phone-screen" aria-labelledby="phone-title">
      <h3>
        {state.phone.call === "ringing"
          ? `Incoming call from ${state.phone.contact}`
          : state.phone.call === "active"
          ? "Simulated call active"
          : "Phone ready"}
      </h3>
      <p>No real phone, message, or telephony transport is used.</p>
      <div className="quick-grid">
        <button
          onClick={() => dispatch("phone.incoming", { contact: "Maya" })}
          disabled={state.phone.call !== "idle"}
        >
          Incoming call
        </button>
        <button
          onClick={() => dispatch("phone.accept")}
          disabled={state.phone.call !== "ringing"}
        >
          Accept
        </button>
        <button onClick={() => dispatch("phone.end")}>End call</button>
      </div>
    </section>
  );
}
