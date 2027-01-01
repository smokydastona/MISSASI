import React from "react";
import { useSimulationState } from "../../core/store";

const APP_TITLES: Record<string, string> = {
  trails: "Trails",
  aircraft: "Aircraft",
  ships: "Ships",
  weather: "Weather Radio",
  climate: "Climate",
  energy: "Energy",
  water: "Water Tanks",
  level: "Leveling",
  track: "Track",
  lights: "Lighting",
  ambient: "Ambient",
  pictures: "Pictures",
  videos: "Videos",
  settings: "Settings",
};

function useAppContext(app: string) {
  const state = useSimulationState();
  return { app, state };
}

export function GenericAppScreen({ app }: { app: string }): React.ReactElement {
  const { state } = useAppContext(app);
  const title = APP_TITLES[app] ?? app;
  return (
    <section className="app-screen" aria-labelledby={`${app}-title`}>
      <header className="app-header">
        <h2 id={`${app}-title`}>{title}</h2>
        <p className="app-subtitle">Synthetic simulation — no vehicle control.</p>
      </header>
      <div className="app-body">
        <dl className="state-grid">
          <dt>Ignition</dt>
          <dd>{state.vehicle.ignition ? "On" : "Off"}</dd>
          <dt>Gear</dt>
          <dd>{state.vehicle.gear}</dd>
          <dt>Speed</dt>
          <dd>{state.vehicle.speedKph} km/h</dd>
          <dt>Battery</dt>
          <dd>{state.vehicle.batteryVoltage.toFixed(2)} V</dd>
          <dt>Gateway</dt>
          <dd>{state.gateway.connection}</dd>
          <dt>Media</dt>
          <dd>{state.media.playing ? "Playing" : "Paused"} · source {state.media.source}</dd>
          <dt>Navigation</dt>
          <dd>{state.navigation.status}</dd>
          <dt>Camera</dt>
          <dd>{state.os.camera.source} · {state.os.camera.status}</dd>
        </dl>
        <p className="app-note">
          {title} controls are represented as simulated state. Detailed native parity is in progress.
        </p>
      </div>
    </section>
  );
}
