import { useEffect, useMemo, useState } from "react";
import type { ReactElement } from "react";
import { simulationStore, useSimulationState } from "../core/store";
import { applyTheme, loadThemeManifest, type ThemeManifestEntry } from "../adapters/manifest";
import type { SessionEvent } from "../core/types";
import { StatusBadge } from "../components/primitives";
import "../styles/app.css";

type Mode = "os" | "companion" | "design" | "animation" | "engineering";

const MODES: readonly { id: Mode; label: string; eyebrow: string }[] = [
  { id: "os", label: "MISSASI OS", eyebrow: "Head unit" },
  { id: "companion", label: "MISSASI Remote", eyebrow: "Secure companion" },
  { id: "design", label: "Design Studio", eyebrow: "SassyGlass" },
  { id: "animation", label: "Animation Lab", eyebrow: "Miss Sassy" },
  { id: "engineering", label: "Engineering Lab", eyebrow: "Virtual hardware" },
];

function dispatch(type: SessionEvent["type"], payload: Record<string, unknown> = {}): void {
  simulationStore.dispatch({ type, payload });
}

function StatusPill({ label, value, tone = "neutral" }: { label: string; value: string; tone?: string }): ReactElement {
  return <span className={`status-pill ${tone}`}><b>{label}</b>{value}</span>;
}

function OsMode(): ReactElement {
  const state = useSimulationState();
  return (
    <section className="device-stage" aria-labelledby="os-title">
      <div className="device-frame">
        <header className="device-topbar">
          <div><span className="device-kicker">SIMULATED HEAD UNIT</span><h2 id="os-title">{state.os.screen === "camera-rear" ? "Rear camera" : "MISSASI OS"}</h2></div>
          <StatusPill label="Lifecycle" value={state.lifecycle} tone={state.lifecycle === "ready" ? "success" : "warning"} />
        </header>
        <div className="head-unit-screen">
          {state.os.screen === "camera-rear" ? <div className="camera-view"><span className="simulated-label">SIMULATED CAMERA FEED</span><StatusBadge state={state.os.camera.status === "available" ? "success" : "error"} label={state.os.camera.status === "available" ? "Feed available" : "Feed unavailable"} /><div className="parking-grid" /><strong>Rear parking view</strong><small>{state.os.camera.label}</small></div> : <>
            <div className="hero-copy"><span className="device-kicker">SASSYGLASS / {state.lifecycle.toUpperCase()}</span><h3>{state.lifecycle === "ready" ? "Ready for the road." : "MISSASI is waking up."}</h3><p>Interactive browser preview. No vehicle, camera, gateway, or hardware is connected.</p></div>
            <div className="quick-grid"><button onClick={() => dispatch("vehicle.gear", { gear: "reverse" })} disabled={state.lifecycle !== "ready"}>Reverse camera</button><button onClick={() => dispatch("gateway.connect")}>Connect gateway</button><button onClick={() => dispatch("camera.failure")} className="danger">Inject camera failure</button><button onClick={() => dispatch("scenario.tick")}>Advance tick</button></div>
          </>}
        </div>
        <footer className="device-footer"><StatusPill label="Ignition" value={state.vehicle.ignition ? "On" : "Off"} /><StatusPill label="Gear" value={state.vehicle.gear} /><StatusPill label="Evidence" value="Simulated only" tone="warning" /></footer>
      </div>
    </section>
  );
}

function CompanionMode(): ReactElement {
  const state = useSimulationState();
  const [tab, setTab] = useState("status");
  const tabs = ["status", "health", "assistant", "diagnostics", "recovery", "more"];
  return <section className="companion-panel" aria-labelledby="remote-title"><div className="phone-frame"><header><span className="device-kicker">SIMULATED ANDROID COMPANION</span><h2 id="remote-title">MISSASI Remote</h2></header><nav className="tab-row" aria-label="Remote tabs">{tabs.map((item) => <button key={item} className={tab === item ? "selected" : ""} onClick={() => setTab(item)}>{item}</button>)}</nav><div className="phone-content"><div className="state-card"><span className="state-dot" /> Gateway {state.gateway.connection}<small>Last-known snapshot · sequence {state.gateway.sequence}</small></div><h3>{tab[0].toUpperCase() + tab.slice(1)}</h3><p>{tab === "diagnostics" ? "Synthetic event stream from the shared simulation session." : "This preview never requests production pairing secrets or opens a TLS session."}</p><button onClick={() => dispatch(state.gateway.connection === "connected" ? "gateway.disconnect" : "gateway.connect")}>{state.gateway.connection === "connected" ? "Disconnect simulated gateway" : "Connect simulated gateway"}</button></div></div></section>;
}

function LaboratoryMode({ mode }: { mode: Exclude<Mode, "os" | "companion"> }): ReactElement {
  const state = useSimulationState();
  const config = mode === "design" ? ["Token inspector", "Component states", "Viewport lab"] : mode === "animation" ? ["Catalogue", "Frame player", "Quality gate"] : ["Virtual hardware", "Fault injection", "Diagnostics"];
  return <section className="lab-panel" aria-labelledby="lab-title"><div className="panel-heading"><div><span className="device-kicker">MISSASI SIMULATION WORKSPACE</span><h2 id="lab-title">{MODES.find((item) => item.id === mode)?.label}</h2></div><StatusPill label="Session" value={`${state.diagnostics.length} events`} /></div><div className="lab-grid">{config.map((item, index) => <article className="lab-card" key={item}><span className="card-index">0{index + 1}</span><h3>{item}</h3><p>{mode === "engineering" && index === 1 ? "Inject deterministic failures and observe recovery paths." : mode === "animation" && index === 2 ? "Validate decoded-frame integrity without claiming visual approval." : "Shared state, provenance, and evidence boundaries stay visible."}</p><button onClick={() => dispatch("scenario.tick")}>Inspect</button></article>)}</div></section>;
}

export function App(): ReactElement {
  const [mode, setMode] = useState<Mode>("os");
  const [themes, setThemes] = useState<readonly ThemeManifestEntry[]>([]);
  const [themeId, setThemeId] = useState("midnight-sassy");
  const state = useSimulationState();
  useEffect(() => {
    loadThemeManifest().then((manifest) => {
      setThemes(manifest.themes);
      const selected = manifest.themes.find((theme) => theme.id === themeId) ?? manifest.themes[0];
      if (selected) applyTheme(selected);
    }).catch(() => setThemes([]));
  }, [themeId]);
  const changeTheme = (id: string): void => {
    const selected = themes.find((theme) => theme.id === id);
    if (!selected) return;
    setThemeId(id);
    applyTheme(selected);
  };
  const modeLabel = useMemo(() => MODES.find((item) => item.id === mode)?.label ?? mode, [mode]);
  return <div className="app-shell"><aside className="sidebar"><div className="brand"><span className="brand-mark">M</span><div><strong>MISSASI</strong><small>Interactive Simulator</small></div></div><nav aria-label="Simulator modes">{MODES.map((item) => <button key={item.id} className={mode === item.id ? "active" : ""} onClick={() => setMode(item.id)}><span>{item.eyebrow}</span><b>{item.label}</b></button>)}</nav><div className="sidebar-note"><strong>Simulation boundary</strong><p>Every reading, device, route, camera, and companion session is synthetic.</p></div></aside><main><header className="global-header"><div><span className="device-kicker">MISSASI / BROWSER LAB</span><h1>{modeLabel}</h1></div><div className="global-actions"><label className="theme-picker">Theme<select value={themeId} onChange={(event) => changeTheme(event.target.value)} disabled={themes.length === 0}>{themes.map((theme) => <option key={theme.id} value={theme.id}>{theme.name}</option>)}</select></label><button onClick={() => dispatch(state.vehicle.ignition ? "ignition.off" : "ignition.on")}>{state.vehicle.ignition ? "Ignition off" : "Ignition on"}</button><button onClick={() => simulationStore.reset()}>Reset session</button></div></header><div className="status-strip"><StatusPill label="Lifecycle" value={state.lifecycle} tone={state.lifecycle === "ready" ? "success" : "warning"} /><StatusPill label="Gateway" value={state.gateway.connection} /><StatusPill label="Vehicle" value={`${state.vehicle.gear} · ${state.vehicle.speedKph} km/h`} /><StatusPill label="Clock" value={`tick ${state.clock.tick}`} /></div>{mode === "os" ? <OsMode /> : mode === "companion" ? <CompanionMode /> : <LaboratoryMode mode={mode} />}<section className="event-log" aria-labelledby="event-log-title"><div className="panel-heading"><h2 id="event-log-title">Session events</h2><span>{state.evidence.classification.toUpperCase()} · no hardware evidence promotion</span></div>{state.diagnostics.slice(-4).reverse().map((entry) => <div className="event-row" key={entry.id}><span>{entry.sequence.toString().padStart(2, "0")}</span><b>{entry.type}</b><small>{entry.detail}</small></div>)}</section></main></div>;
}
