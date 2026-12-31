import type { ReactElement } from "react";
import { useSimulationState, dispatch } from "../../core/store";
import { SassyAvatar } from "../SassyAvatar";

export function RemoteScreen(): ReactElement {
  const state = useSimulationState();

  return (
    <section className="remote-screen" aria-labelledby="remote-title">
      <header>
        <span className="device-kicker">SIMULATED ANDROID COMPANION</span>
        <h2 id="remote-title">MISSASI Remote</h2>
      </header>
      
      <div className="remote-content">
        <div className="state-card">
          <span className="state-dot" />
          <span>Gateway {state.gateway.connection}</span>
          <small>Last-known snapshot · sequence {state.gateway.sequence}</small>
        </div>
        
        <h3>{state.companion.screen[0].toUpperCase() + state.companion.screen.slice(1)}</h3>
        <p>
          {state.companion.screen === "diagnostics" 
            ? "Synthetic event stream from the shared simulation session."
            : "This preview never requests production pairing secrets or opens a TLS session."}
        </p>
        
        <div className="state-card">
          <strong>Pairing</strong><small>{state.companion.pairing.replaceAll("-", " ")}</small>
        </div>
        
        <div className="global-actions">
          <button 
            onClick={() => dispatch("pairing.begin")}
            disabled={state.companion.pairing === "waiting-approval"}
          >
            Begin pairing
          </button>
          <button 
            onClick={() => dispatch("pairing.approve")}
            disabled={state.companion.pairing !== "waiting-approval"}
          >
            Approve
          </button>
          <button 
            onClick={() => dispatch("pairing.reject")}
            disabled={state.companion.pairing !== "waiting-approval"}
          >
            Reject
          </button>
          
          <button 
            onClick={() =>
              dispatch(state.gateway.connection === "connected" ? "gateway.disconnect" : "gateway.connect")
            }
          >
            {state.gateway.connection === "connected" 
                ? "Disconnect simulated gateway" 
                : "Connect simulated gateway"}
            </button>
          </div>
        </div>
        <div className="mascot-corner" aria-hidden="true">
          <SassyAvatar mood="listening" size="mini" />
        </div>
    </section>
  );
}
