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
  const [app, setApp] = useState("home");
  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent): void => {
      const key = event.key.toLowerCase();
      if (key === "a") dispatch("control.rotate", { control: "volume_encoder", delta: -1 });
      else if (key === "d") dispatch("control.rotate", { control: "volume_encoder", delta: 1 });
      else if (key === "s" || key === "enter") dispatch("control.press", { control: "volume_encoder" });
      else if (key === "h") dispatch("control.press", { control: "home" });
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);
  const apps = ["home", "navigation", "media", "radio", "phone", "cameras", "vehicle"];
  const title = app === "home" ? "MISSASI OS" : app[0].toUpperCase() + app.slice(1);
  const content = app === "navigation" ? <><h3>Demo overlook</h3><p>{state.navigation.status === "gps-unavailable" ? "GPS unavailable. Last-known route retained; this is not live navigation guidance." : "Synthetic route · 12.4 km remaining · ETA unavailable by design."}</p><button onClick={() => dispatch(state.navigation.status === "navigating" ? "navigation.cancel" : "navigation.start", { destination: "Demo overlook" })}>{state.navigation.status === "navigating" ? "Cancel route" : "Start route"}</button></> : app === "media" ? <><h3>{state.media.playing ? `Playing synthetic track ${state.media.track + 1}` : "Media paused"}</h3><p>Offline demonstration library. No third-party service is contacted.</p><div className="quick-grid"><button onClick={() => dispatch(state.media.playing ? "media.pause" : "media.play")}>{state.media.playing ? "Pause" : "Play"}</button><button onClick={() => dispatch("media.previous")}>Previous</button><button onClick={() => dispatch("media.next")}>Next</button></div></> : app === "radio" ? <><h3>FM 101.7 · Demo station</h3><p>Signal strength: synthetic · RDS: MISSASI DEMO</p><button onClick={() => dispatch("scenario.tick")}>Scan synthetic stations</button></> : app === "phone" ? <><h3>{state.phone.call === "ringing" ? `Incoming call from ${state.phone.contact}` : state.phone.call === "active" ? "Simulated call active" : "Phone ready"}</h3><p>No real phone, message, or telephony transport is used.</p><div className="quick-grid"><button onClick={() => dispatch("phone.incoming", { contact: "Maya" })}>Incoming call</button><button onClick={() => dispatch("phone.accept")} disabled={state.phone.call !== "ringing"}>Accept</button><button onClick={() => dispatch("phone.end")}>End call</button></div></> : app === "cameras" || state.os.screen === "camera-rear" ? <div className="camera-view"><span className="simulated-label">SIMULATED CAMERA FEED</span><StatusBadge state={state.os.camera.status === "available" ? "success" : "error"} label={state.os.camera.status === "available" ? "Feed available" : "Feed unavailable"} /><div className="parking-grid" /><strong>{state.os.camera.source === "rear" ? "Rear parking view" : "Camera overview"}</strong><small>{state.os.camera.label}</small><button onClick={() => dispatch(state.os.camera.status === "failed" ? "camera.recover" : "camera.failure")}>{state.os.camera.status === "failed" ? "Recover camera" : "Inject camera failure"}</button></div> : app === "vehicle" ? <><h3>Vehicle state</h3><p>Speed {state.vehicle.speedKph} km/h · gear {state.vehicle.gear} · battery {state.vehicle.batteryVoltage.toFixed(1)} V</p><button onClick={() => dispatch("vehicle.gear", { gear: state.vehicle.gear === "reverse" ? "park" : "reverse" })} disabled={state.lifecycle !== "ready"}>{state.vehicle.gear === "reverse" ? "Exit reverse" : "Select reverse"}</button></> : <><div className="hero-copy"><span className="device-kicker">SASSYGLASS / {state.lifecycle.toUpperCase()}</span><h3>{state.lifecycle === "ready" ? "Ready for the road." : "MISSASI is waking up."}</h3><p>Interactive browser preview. No vehicle, camera, gateway, or hardware is connected.</p></div><div className="quick-grid"><button onClick={() => dispatch(state.vehicle.gear === "reverse" ? "vehicle.gear" : "vehicle.gear", { gear: state.vehicle.gear === "reverse" ? "park" : "reverse" })} disabled={state.lifecycle !== "ready"}>Reverse camera</button><button onClick={() => dispatch("gateway.connect")}>Connect gateway</button><button onClick={() => dispatch("scenario.tick")}>Advance tick</button></div></>;
  return <section className="device-stage" aria-labelledby="os-title"><div className="device-frame"><header className="device-topbar"><div><span className="device-kicker">SIMULATED HEAD UNIT</span><h2 id="os-title">{title}</h2></div><StatusPill label="Lifecycle" value={state.lifecycle} tone={state.lifecycle === "ready" ? "success" : "warning"} /></header><nav className="tab-row" aria-label="Head unit applications">{apps.map((item) => <button key={item} className={app === item ? "selected" : ""} onClick={() => setApp(item)}>{item}</button>)}</nav><div className="head-unit-screen">{content}</div><footer className="device-footer"><StatusPill label="Ignition" value={state.vehicle.ignition ? "On" : "Off"} /><StatusPill label="Gear" value={state.vehicle.gear} /><StatusPill label="Media" value={state.media.playing ? "Playing" : "Paused"} /><StatusPill label="Evidence" value="Simulated only" tone="warning" /></footer></div></section>;
}

function CompanionMode(): ReactElement {
  const state = useSimulationState();
  const [tab, setTab] = useState("status");
  const tabs = ["status", "health", "assistant", "diagnostics", "recovery", "more"];
  return <section className="companion-panel" aria-labelledby="remote-title"><div className="phone-frame"><header><span className="device-kicker">SIMULATED ANDROID COMPANION</span><h2 id="remote-title">MISSASI Remote</h2></header><nav className="tab-row" aria-label="Remote tabs">{tabs.map((item) => <button key={item} className={tab === item ? "selected" : ""} onClick={() => setTab(item)}>{item}</button>)}</nav><div className="phone-content"><div className="state-card"><span className="state-dot" /> Gateway {state.gateway.connection}<small>Last-known snapshot · sequence {state.gateway.sequence}</small></div><h3>{tab[0].toUpperCase() + tab.slice(1)}</h3><p>{tab === "diagnostics" ? "Synthetic event stream from the shared simulation session." : "This preview never requests production pairing secrets or opens a TLS session."}</p><div className="state-card"><strong>Pairing</strong><small>{state.companion.pairing.replaceAll("-", " ")}</small></div><div className="global-actions"><button onClick={() => dispatch("pairing.begin")} disabled={state.companion.pairing === "waiting-approval"}>Begin pairing</button><button onClick={() => dispatch("pairing.approve")} disabled={state.companion.pairing !== "waiting-approval"}>Approve</button><button onClick={() => dispatch("pairing.reject")} disabled={state.companion.pairing !== "waiting-approval"}>Reject</button></div><button onClick={() => dispatch(state.gateway.connection === "connected" ? "gateway.disconnect" : "gateway.connect")}>{state.gateway.connection === "connected" ? "Disconnect simulated gateway" : "Connect simulated gateway"}</button></div></div></section>;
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
  return <div className="app-shell"><aside className="sidebar"><div className="brand"><span className="brand-mark">M</span><div><strong>MISSASI</strong><small>Interactive Simulator</small></div></div><nav aria-label="Simulator modes">{MODES.map((item) => <button key={item.id} className={mode === item.id ? "active" : ""} onClick={() => setMode(item.id)}><span>{item.eyebrow}</span><b>{item.label}</b></button>)}</nav><div className="sidebar-note"><strong>Simulation boundary</strong><p>Every reading, device, route, camera, and companion session is synthetic.</p></div></aside><main><header className="global-header"><div><span className="device-kicker">MISSASI / BROWSER LAB</span><h1>{modeLabel}</h1></div><div className="global-actions"><label className="theme-picker">Theme<select value={themeId} onChange={(event) => changeTheme(event.target.value)} disabled={themes.length === 0}>{themes.map((theme) => <option key={theme.id} value={theme.id}>{theme.name}</option>)}</select></label><button onClick={() => dispatch(state.vehicle.ignition ? "ignition.off" : "ignition.on")}>{state.vehicle.ignition ? "Ignition off" : "Ignition on"}</button><button onClick={() => simulationStore.reset()}>Reset session</button></div></header><div className="status-strip"><StatusPill label="Lifecycle" value={state.lifecycle} tone={state.lifecycle === "ready" ? "success" : "warning"} /><StatusPill label="Gateway" value={state.gateway.connection} /><StatusPill label="Vehicle" value={`${state.vehicle.gear} · ${state.vehicle.speedKph} km/h`} /><StatusPill label="Volume" value={`${state.controls.volume}%`} /><StatusPill label="Clock" value={`tick ${state.clock.tick}`} /></div>{mode === "os" ? <OsMode /> : mode === "companion" ? <CompanionMode /> : <LaboratoryMode mode={mode} />}<section className="event-log" aria-labelledby="event-log-title"><div className="panel-heading"><h2 id="event-log-title">Session events</h2><span>{state.evidence.classification.toUpperCase()} · no hardware evidence promotion</span></div>{state.diagnostics.slice(-4).reverse().map((entry) => <div className="event-row" key={entry.id}><span>{entry.sequence.toString().padStart(2, "0")}</span><b>{entry.type}</b><small>{entry.detail}</small></div>)}</section></main></div>;
}
