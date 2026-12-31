import { useMemo, useState } from "react";
import type { ReactElement } from "react";
import { dispatch, useSimulationState } from "../../core/store";
import { SassyAvatar } from "../SassyAvatar";

const DESTINATIONS = ["Demo overlook", "Sassy market", "Moonlight marina"];

export function NavigationScreen(): ReactElement {
  const state = useSimulationState();
  const [destination, setDestination] = useState(DESTINATIONS[0]);
  const navigating = state.navigation.status === "navigating";
  const gpsLost = state.navigation.status === "gps-unavailable";
  const distance = state.navigation.distanceRemainingKm ?? 0;
  const progress = useMemo(() => navigating ? Math.max(8, Math.min(92, 100 - distance * 4.8)) : 6, [distance, navigating]);

  return (
    <section className="navigation-screen nav-experience" aria-labelledby="nav-title">
      <div className="screen-intro">
        <div>
          <span className="device-kicker">SYNTHETIC ROUTE PREVIEW</span>
          <h3 id="nav-title">{gpsLost ? "Finding the signal…" : navigating ? `To ${state.navigation.destination}` : "Where shall we go?"}</h3>
          <p>{gpsLost ? "Last-known route retained. This is not live navigation guidance." : "A local demonstration map with no real location services."}</p>
        </div>
        <span className={`status-dot ${gpsLost ? "warning" : navigating ? "success" : ""}`}>{gpsLost ? "GPS lost" : navigating ? "Routing" : "Ready"}</span>
      </div>
      <div className="nav-map" role="img" aria-label="Synthetic map with a highlighted route">
        <span className="map-road map-road-one" />
        <span className="map-road map-road-two" />
        <span className="map-road map-road-three" />
        <span className="map-route" style={{ left: `${progress}%` }} />
        <span className="map-car" style={{ left: `${progress}%` }}>◆</span>
        <span className="map-destination">◎</span>
        <div className="map-label map-label-top">SASSYGLASS DISTRICT</div>
        <div className="map-label map-label-bottom">DEMO OVERLOOK</div>
      </div>
      <div className="nav-summary">
        <div><b>{navigating ? `${distance.toFixed(1)} km` : "—"}</b><small>remaining</small></div>
        <div><b>{navigating ? "12 min" : "—"}</b><small>synthetic ETA</small></div>
        <div><b>{navigating ? "Next turn" : "No route"}</b><small>{navigating ? "Follow the pink line" : "Choose a destination"}</small></div>
      </div>
      <div className="nav-controls">
        <select value={destination} onChange={(event) => setDestination(event.target.value)} aria-label="Demo destination">
          {DESTINATIONS.map((item) => <option key={item}>{item}</option>)}
        </select>
        <button onClick={() => dispatch(navigating ? "navigation.cancel" : "navigation.start", { destination })}>
          {navigating ? "Cancel route" : "Start demo route"}
        </button>
        <button onClick={() => dispatch(gpsLost ? "gps.recover" : "gps.loss")}>
          {gpsLost ? "Recover GPS" : "Simulate GPS loss"}
        </button>
      </div>
      <div className="mascot-corner" aria-hidden="true">
        <SassyAvatar mood="navigating" size="mini" />
      </div>
    </section>
  );
}
