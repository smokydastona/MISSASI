import { useState } from "react";
import type { ReactElement, ReactNode } from "react";
import { useSimulationState, dispatch } from "../../core/store";

function Screen({ title, children }: { title: string; children: ReactNode }): ReactElement {
  return (
    <section className="app-screen" aria-labelledby={`${title.toLowerCase()}-title`}>
      <header className="app-header">
        <h2 id={`${title.toLowerCase()}-title`}>{title}</h2>
        <p className="app-subtitle">Synthetic simulation — no vehicle control.</p>
      </header>
      <div className="app-body">{children}</div>
    </section>
  );
}

export function TrailsScreen(): ReactElement {
  const state = useSimulationState();
  return (
    <Screen title="Trails">
      <dl className="state-grid">
        <dt>Trail mode</dt><dd>{state.navigation.status}</dd>
        <dt>Destination</dt><dd>{state.navigation.destination ?? "None"}</dd>
        <dt>Distance remaining</dt><dd>{state.navigation.distanceRemainingKm ?? "—"} km</dd>
      </dl>
      <div className="global-actions">
        <button onClick={() => dispatch("navigation.start", { destination: "Trailhead overlook" })}>Start trail route</button>
        <button onClick={() => dispatch("navigation.cancel")}>Cancel route</button>
      </div>
    </Screen>
  );
}

export function AircraftScreen(): ReactElement {
  const state = useSimulationState();
  return (
    <Screen title="Aircraft">
      <dl className="state-grid">
        <dt>Tracking</dt><dd>{state.navigation.status === "gps-unavailable" ? "GPS unavailable" : "GPS available"}</dd>
        <dt>Altitude</dt><dd>— m</dd>
        <dt>Heading</dt><dd>—°</dd>
      </dl>
      <div className="global-actions">
        <button onClick={() => dispatch("gps.loss")}>Simulate GPS loss</button>
        <button onClick={() => dispatch("gps.recover")}>Recover GPS</button>
      </div>
    </Screen>
  );
}

export function ShipsScreen(): ReactElement {
  const state = useSimulationState();
  return (
    <Screen title="Ships">
      <dl className="state-grid">
        <dt>Vessel tracking</dt><dd>{state.gateway.connection}</dd>
        <dt>Position</dt><dd>Simulated</dd>
        <dt>Speed over ground</dt><dd>{state.vehicle.speedKph} km/h</dd>
      </dl>
    </Screen>
  );
}

export function WeatherScreen(): ReactElement {
  return (
    <Screen title="Weather Radio">
      <dl className="state-grid">
        <dt>Band</dt><dd>WX</dd>
        <dt>Channel</dt><dd>1</dd>
        <dt>Alert</dt><dd>None</dd>
      </dl>
      <div className="global-actions">
        <button onClick={() => dispatch("media.play", { source: "radio" })}>Tune weather band</button>
      </div>
    </Screen>
  );
}

export function ClimateScreen(): ReactElement {
  const [temp, setTemp] = useState(21);
  return (
    <Screen title="Climate">
      <dl className="state-grid">
        <dt>Temperature</dt><dd>{temp}°C</dd>
        <dt>Fan</dt><dd>Auto</dd>
        <dt>Mode</dt><dd>Auto</dd>
      </dl>
      <div className="global-actions">
        <button onClick={() => setTemp((t: number) => Math.max(16, t - 1))}>−</button>
        <button onClick={() => setTemp((t: number) => Math.min(30, t + 1))}>+</button>
      </div>
    </Screen>
  );
}

export function EnergyScreen(): ReactElement {
  const state = useSimulationState();
  return (
    <Screen title="Energy">
      <dl className="state-grid">
        <dt>Battery voltage</dt><dd>{state.vehicle.batteryVoltage.toFixed(2)} V</dd>
        <dt>Charge</dt><dd>78%</dd>
        <dt>Consumption</dt><dd>0.4 kW</dd>
      </dl>
    </Screen>
  );
}

export function WaterScreen(): ReactElement {
  return (
    <Screen title="Water Tanks">
      <dl className="state-grid">
        <dt>Fresh water</dt><dd>62%</dd>
        <dt>Grey water</dt><dd>18%</dd>
        <dt>Black water</dt><dd>5%</dd>
      </dl>
    </Screen>
  );
}

export function LevelScreen(): ReactElement {
  return (
    <Screen title="Leveling">
      <dl className="state-grid">
        <dt>Pitch</dt><dd>0.0°</dd>
        <dt>Roll</dt><dd>0.0°</dd>
        <dt>Status</dt><dd>Level</dd>
      </dl>
    </Screen>
  );
}

export function TrackScreen(): ReactElement {
  const state = useSimulationState();
  return (
    <Screen title="Track">
      <dl className="state-grid">
        <dt>Recording</dt><dd>{state.navigation.status === "navigating" ? "Active" : "Idle"}</dd>
        <dt>Distance</dt><dd>{state.navigation.distanceRemainingKm ?? 0} km</dd>
      </dl>
      <div className="global-actions">
        <button onClick={() => dispatch("navigation.start", { destination: "Demo overlook" })}>Start track</button>
      </div>
    </Screen>
  );
}

export function LightsScreen(): ReactElement {
  return (
    <Screen title="Lighting">
      <dl className="state-grid">
        <dt>Headlights</dt><dd>Auto</dd>
        <dt>Brightness</dt><dd>80%</dd>
        <dt>Ambient</dt><dd>On</dd>
      </dl>
    </Screen>
  );
}

export function AmbientScreen(): ReactElement {
  return (
    <Screen title="Ambient">
      <dl className="state-grid">
        <dt>Scene</dt><dd>Sunset</dd>
        <dt>Effect</dt><dd>Breathing</dd>
        <dt>Intensity</dt><dd>60%</dd>
      </dl>
    </Screen>
  );
}

export function PicturesScreen(): ReactElement {
  return (
    <Screen title="Pictures">
      <div className="app-body"><p>No images captured. Camera feeds can be saved as pictures.</p></div>
    </Screen>
  );
}

export function VideosScreen(): ReactElement {
  return (
    <Screen title="Videos">
      <div className="app-body"><p>No videos recorded. Use the camera to capture a clip.</p></div>
    </Screen>
  );
}

export function SettingsScreen(): ReactElement {
  return (
    <Screen title="Settings">
      <dl className="state-grid">
        <dt>Theme</dt><dd>SassyGlass</dd>
        <dt>Reduced motion</dt><dd>System</dd>
        <dt>Rotary config</dt><dd>Single</dd>
      </dl>
    </Screen>
  );
}
