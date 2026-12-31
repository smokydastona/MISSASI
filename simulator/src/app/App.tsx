import { useEffect, useMemo, useState } from "react";
import type { ReactElement } from "react";
import { simulationStore, useSimulationState } from "../core/store";
import { applyTheme, loadThemeManifest, type ThemeManifestEntry } from "../adapters/manifest";
import type { SessionEvent } from "../core/types";
import { StatusBadge } from "../components/primitives";
import { animationFramePath, nextFrame } from "../modes/animation/catalog";
import { scenarioCatalog } from "../scenarios/runner";
import { decodePreferences, encodePreferences, type SimulatorPreferences } from "../core/persistence";
import { BrandLockup } from "./brand";
import { SassyAvatar } from "../components/SassyAvatar";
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
  const content = app === "navigation" ? (
    <>
      <h3>Demo overlook</h3>
      <p>
        {state.navigation.status === "gps-unavailable"
          ? "GPS unavailable. Last-known route retained; this is not live navigation guidance."
          : "Synthetic route · 12.4 km remaining · ETA unavailable by design."}
      </p>
      <button
        onClick={() =>
          dispatch(
            state.navigation.status === "navigating" ? "navigation.cancel" : "navigation.start",
            { destination: "Demo overlook" }
          )
        }
      >
        {state.navigation.status === "navigating" ? "Cancel route" : "Start route"}
      </button>
    </>
  ) : app === "media" ? (
    <>
      <h3>{state.media.playing ? `Playing synthetic track ${state.media.track + 1}` : "Media paused"}</h3>
      <p>Offline demonstration library. No third-party service is contacted.</p>
      <div className="quick-grid">
        <button onClick={() => dispatch(state.media.playing ? "media.pause" : "media.play")}>
          {state.media.playing ? "Pause" : "Play"}
        </button>
        <button onClick={() => dispatch("media.previous")}>Previous</button>
        <button onClick={() => dispatch("media.next")}>Next</button>
      </div>
    </>
  ) : app === "radio" ? (
    <>
      <h3>FM 101.7 · Demo station</h3>
      <p>Signal strength: synthetic · RDS: MISSASI DEMO</p>
      <button onClick={() => dispatch("scenario.tick")}>Scan synthetic stations</button>
    </>
  ) : app === "phone" ? (
    <>
      <h3>
        {state.phone.call === "ringing"
          ? `Incoming call from ${state.phone.contact}`
          : state.phone.call === "active"
          ? "Simulated call active"
          : "Phone ready"}
      </h3>
      <p>No real phone, message, or telephony transport is used.</p>
      <div className="quick-grid">
        <button onClick={() => dispatch("phone.incoming", { contact: "Maya" })}>Incoming call</button>
        <button onClick={() => dispatch("phone.accept")} disabled={state.phone.call !== "ringing"}>
          Accept
        </button>
        <button onClick={() => dispatch("phone.end")}>End call</button>
      </div>
    </>
  ) : app === "cameras" || state.os.screen === "camera-rear" ? (
    <div className="camera-view">
      <span className="simulated-label">SIMULATED CAMERA FEED</span>
      <StatusBadge
        state={state.os.camera.status === "available" ? "success" : "error"}
        label={state.os.camera.status === "available" ? "Feed available" : "Feed unavailable"}
      />
      <div className="parking-grid" />
      <strong>{state.os.camera.source === "rear" ? "Rear parking view" : "Camera overview"}</strong>
      <small>{state.os.camera.label}</small>
      <button
        onClick={() =>
          dispatch(state.os.camera.status === "failed" ? "camera.recover" : "camera.failure")
        }
      >
        {state.os.camera.status === "failed" ? "Recover camera" : "Inject camera failure"}
      </button>
    </div>
  ) : app === "vehicle" ? (
    <>
      <h3>Vehicle state</h3>
      <p>Speed {state.vehicle.speedKph} km/h · gear {state.vehicle.gear} · battery {state.vehicle.batteryVoltage.toFixed(1)} V</p>
      <button
        onClick={() =>
          dispatch("vehicle.gear", { gear: state.vehicle.gear === "reverse" ? "park" : "reverse" })
        }
        disabled={state.lifecycle !== "ready"}
      >
        {state.vehicle.gear === "reverse" ? "Exit reverse" : "Select reverse"}
      </button>
    </>
  ) : (
    <>
      <div className="hero-copy">
        <span className="device-kicker">SASSYGLASS / {state.lifecycle.toUpperCase()}</span>
        <h3>{state.lifecycle === "ready" ? "Ready for the road." : "MISSASI is waking up."}</h3>
        <p>Interactive browser preview. No vehicle, camera, gateway, or hardware is connected.</p>
      </div>
      <div className="quick-grid">
        <button
          onClick={() =>
            dispatch("vehicle.gear", { gear: state.vehicle.gear === "reverse" ? "park" : "reverse" })
          }
          disabled={state.lifecycle !== "ready"}
        >
          Reverse camera
        </button>
        <button onClick={() => dispatch("gateway.connect")}>Connect gateway</button>
        <button onClick={() => dispatch("scenario.tick")}>Advance tick</button>
      </div>
    </>
  );
  return (
    <section className="device-stage" aria-labelledby="os-title">
      <div className="device-frame">
        <header className="device-topbar">
          <div>
            <span className="device-kicker">SIMULATED HEAD UNIT</span>
            <h2 id="os-title">{title}</h2>
          </div>
          <StatusPill
            label="Lifecycle"
            value={state.lifecycle}
            tone={state.lifecycle === "ready" ? "success" : "warning"}
          />
        </header>
        <nav className="tab-row" aria-label="Head unit applications">
          {apps.map((item) => (
            <button key={item} className={app === item ? "selected" : ""} onClick={() => setApp(item)}>
              {item}
            </button>
          ))}
        </nav>
        <div className="head-unit-screen">{content}</div>
        <footer className="device-footer">
          <StatusPill label="Ignition" value={state.vehicle.ignition ? "On" : "Off"} />
          <StatusPill label="Gear" value={state.vehicle.gear} />
          <StatusPill label="Media" value={state.media.playing ? "Playing" : "Paused"} />
          <StatusPill label="Evidence" value="Simulated only" tone="warning" />
        </footer>
      </div>
    </section>
  );
}

function CompanionMode(): ReactElement {
  const state = useSimulationState();
  const [tab, setTab] = useState("status");
  const tabs = ["status", "health", "assistant", "diagnostics", "recovery", "more"];
  return (
    <section className="companion-panel" aria-labelledby="remote-title">
      <div className="phone-frame">
        <header>
          <span className="device-kicker">SIMULATED ANDROID COMPANION</span>
          <h2 id="remote-title">MISSASI Remote</h2>
        </header>
        <nav className="tab-row" aria-label="Remote tabs">
          {tabs.map((item) => (
            <button key={item} className={tab === item ? "selected" : ""} onClick={() => setTab(item)}>
              {item}
            </button>
          ))}
        </nav>
        <div className="phone-content">
          <div className="state-card">
            <span className="state-dot" /> Gateway {state.gateway.connection}
            <small>Last-known snapshot · sequence {state.gateway.sequence}</small>
          </div>
          <h3>{tab[0].toUpperCase() + tab.slice(1)}</h3>
          <p>
            {tab === "diagnostics"
              ? "Synthetic event stream from the shared simulation session."
              : "This preview never requests production pairing secrets or opens a TLS session."}
          </p>
          <div className="state-card">
            <strong>Pairing</strong>
            <small>{state.companion.pairing.replaceAll("-", " ")}</small>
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
          </div>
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
    </section>
  );
}

function DesignStudioMode(): ReactElement {
  const [state, setState] = useState("default");
  const states = ["default", "focused", "selected", "disabled", "loading", "error", "offline", "not-verified"];
  const [viewport, setViewport] = useState("1024 × 600");
  return (
    <section className="lab-panel" aria-labelledby="design-title">
      <div className="panel-heading">
        <div>
          <span className="device-kicker">CANONICAL SASSYGLASS TOKENS</span>
          <h2 id="design-title">Design Studio</h2>
        </div>
        <StatusPill label="Theme" value="Live" tone="success" />
      </div>
      <div className="lab-grid">
        <article className="lab-card">
          <span className="card-index">01</span>
          <h3>Component state matrix</h3>
          <select value={state} onChange={(event) => setState(event.target.value)}>
            {states.map((item) => <option key={item}>{item}</option>)}
          </select>
          <div className="glass-surface">
            <StatusBadge state={state as never} />
            <p>Every state is inspectable without implying hardware availability.</p>
            <button disabled={state === "disabled"} aria-busy={state === "loading"}>
              Test control
            </button>
          </div>
        </article>
        <article className="lab-card">
          <span className="card-index">02</span>
          <h3>Viewport lab</h3>
          <select value={viewport} onChange={(event) => setViewport(event.target.value)}>
            {["800 × 480", "1024 × 600", "1280 × 720", "Small Android phone", "Tablet"].map((item) => (
              <option key={item}>{item}</option>
            ))}
          </select>
          <p>Simulated viewport: {viewport}. Density and physical display validation remain unavailable.</p>
          <button onClick={() => dispatch("scenario.tick")}>Inspect overflow</button>
        </article>
        <article className="lab-card">
          <span className="card-index">03</span>
          <h3>Evidence boundary</h3>
          <p>
            Theme changes affect compatible browser previews only. They do not promote camera, vehicle,
            display, or gateway evidence.
          </p>
          <StatusBadge state="not-verified" label="Hardware not verified" />
        </article>
      </div>
    </section>
  );
}

function AnimationLabMode(): ReactElement {
  const [animation, setAnimation] = useState("status-pulse");
  const [frame, setFrame] = useState(0);
  const [looping, setLooping] = useState(true);
  const [frameCount, setFrameCount] = useState(6);
  useEffect(() => {
    fetch(`${import.meta.env.BASE_URL}generated/resource-manifest.json`)
      .then((response) => response.json())
      .then((manifest: { animations: Array<{ id: string; frames: number }> }) => {
        const selected = manifest.animations.find((item) => item.id === animation);
        if (selected) setFrameCount(selected.frames);
      })
      .catch(() => setFrameCount(1));
  }, [animation]);
  const advance = (): void => setFrame((current) => nextFrame(current, frameCount, looping));
  return (
    <section className="lab-panel" aria-labelledby="animation-title">
      <div className="panel-heading">
        <div>
          <span className="device-kicker">FOUNDATION ART / SIMULATED PLAYER</span>
          <h2 id="animation-title">Miss Sassy Animation Lab</h2>
        </div>
        <StatusPill label="Approval" value="Foundation art" tone="warning" />
      </div>
      <div className="animation-lab">
        <div className="animation-stage">
          <img
            src={animationFramePath(animation, frame)}
            alt={`Simulated ${animation} animation frame ${frame + 1} of ${frameCount}`}
          />
          <span className="simulated-label">DECODED FRAME PREVIEW</span>
        </div>
        <div className="animation-controls">
          <label>
            Animation
            <select value={animation} onChange={(event) => { setAnimation(event.target.value); setFrame(0); }}>
              {["loading-spinner", "stale-pulse", "status-pulse", "tab-glow"].map((item) => (
                <option key={item}>{item}</option>
              ))}
            </select>
          </label>
          <label>
            Frame
            <input
              type="range"
              min="0"
              max={Math.max(0, frameCount - 1)}
              value={frame}
              onChange={(event) => setFrame(Number(event.target.value))}
            />
          </label>
          <label>
            <input
              type="checkbox"
              checked={looping}
              onChange={(event) => setLooping(event.target.checked)}
            />
            Loop playback
          </label>
          <button onClick={advance}>Next frame</button>
          <button onClick={() => setFrame(0)}>Restart</button>
        </div>
      </div>
      <p className="lab-disclaimer">
        These four sequences are repository foundation assets, not the complete approved Miss Sassy
        production scene library. Visual approval remains external.
      </p>
    </section>
  );
}

function EngineeringLabMode(): ReactElement {
  const state = useSimulationState();
  const [scenarioId, setScenarioId] = useState("reverse-parking");
  const [step, setStep] = useState(0);
  const scenario = scenarioCatalog.find((item) => item.id === scenarioId) ?? scenarioCatalog[0];
  const runStep = (): void => {
    if (step >= scenario.events.length) return;
    const next = scenario.events[step];
    dispatch(next.type, { ...next.payload });
    setStep((value) => value + 1);
  };
  return (
    <section className="lab-panel" aria-labelledby="engineering-title">
      <div className="panel-heading">
        <div>
          <span className="device-kicker">DETERMINISTIC VIRTUAL HARDWARE</span>
          <h2 id="engineering-title">Engineering Laboratory</h2>
        </div>
        <StatusPill label="Events" value={`${state.diagnostics.length}`} />
      </div>
      <div className="lab-grid">
        <article className="lab-card">
          <span className="card-index">01</span>
          <h3>Scenario runner</h3>
          <select
            value={scenarioId}
            onChange={(event) => { setScenarioId(event.target.value); setStep(0); }}
          >
            {scenarioCatalog.map((item) => (
              <option key={item.id} value={item.id}>{item.title}</option>
            ))}
          </select>
          <p>Step {step} of {scenario.events.length}. Seed {state.clock.seed}; logical results are reproducible.</p>
          <div className="global-actions">
            <button onClick={runStep} disabled={step >= scenario.events.length}>
              Run next step
            </button>
            <button onClick={() => setStep(0)}>Reset steps</button>
          </div>
        </article>
        <article className="lab-card">
          <span className="card-index">02</span>
          <h3>Hardware inventory</h3>
          <p>
            {Object.entries(state.hardware.components).filter(([, item]) => item.connected).length} connected
            of {Object.keys(state.hardware.components).length} virtual components.
          </p>
          {Object.entries(state.hardware.components).slice(0, 5).map(([name, item]) => (
            <StatusPill
              key={name}
              label={name}
              value={item.fault ?? (item.connected ? "ready" : "offline")}
              tone={item.fault ? "warning" : "neutral"}
            />
          ))}
        </article>
        <article className="lab-card">
          <span className="card-index">03</span>
          <h3>Fault injection</h3>
          <p>Camera and gateway faults remain synthetic and cannot alter physical recording or vehicle behavior.</p>
          <button onClick={() => dispatch("fault.inject", { component: "rear-camera", fault: "stale-frame" })}>
            Inject stale camera
          </button>
          <button onClick={() => dispatch("fault.recover", { component: "rear-camera" })}>
            Recover camera
          </button>
        </article>
      </div>
      <div className="event-log">
        <div className="panel-heading">
          <h3>Structured diagnostics</h3>
          <span>synthetic events only</span>
        </div>
        {state.diagnostics.slice(-8).reverse().map((entry) => (
          <div className="event-row" key={entry.id}>
            <span>{entry.sequence}</span>
            <b>{entry.type}</b>
            <small>{entry.detail}</small>
          </div>
        ))}
      </div>
    </section>
  );
}

function LaboratoryMode({ mode }: { mode: Exclude<Mode, "os" | "companion"> }): ReactElement {
  if (mode === "design") return <DesignStudioMode />;
  if (mode === "animation") return <AnimationLabMode />;
  return <EngineeringLabMode />;
}

export function App(): ReactElement {
  const [mode, setMode] = useState<Mode>("os");
  const [themes, setThemes] = useState<readonly ThemeManifestEntry[]>([]);
  const [themeId, setThemeId] = useState("midnight-sassy");
  const [preferencesLoaded, setPreferencesLoaded] = useState(false);
  const [devToolbarOpen, setDevToolbarOpen] = useState(false);
  const state = useSimulationState();
  useEffect(() => {
    const saved = decodePreferences(localStorage.getItem("missasi-simulator-preferences") ?? "");
    if (saved) { setThemeId(saved.themeId); setMode(saved.mode); }
    setPreferencesLoaded(true);
  }, []);
  useEffect(() => {
    if (!preferencesLoaded) return;
    const preferences: SimulatorPreferences = {
      version: 1,
      themeId,
      mode,
      reducedMotion: window.matchMedia("(prefers-reduced-motion: reduce)").matches,
      viewport: { width: window.innerWidth, height: window.innerHeight },
    };
    localStorage.setItem("missasi-simulator-preferences", encodePreferences(preferences));
  }, [mode, preferencesLoaded, themeId]);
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
  return (
    <div className="app-shell">
      <aside className={`sidebar ${devToolbarOpen ? "dev-open" : ""}`} aria-label="Developer toolbar">
        <div className="dev-toolbar-head">
          <div className="dev-toolbar-brand">
            <BrandLockup compact />
          </div>
          <button
            className="dev-toolbar-toggle"
            onClick={() => setDevToolbarOpen(!devToolbarOpen)}
            aria-expanded={devToolbarOpen}
            aria-label="Toggle developer toolbar"
          >
            <span className="dev-toggle-icon" aria-hidden="true">◀</span>
            <span className="dev-toggle-label">Dev</span>
          </button>
        </div>
        <nav className="dev-mode-nav" aria-label="Simulator modes">
          {MODES.map((item) => (
            <button
              key={item.id}
              className={mode === item.id ? "active" : ""}
              onClick={() => setMode(item.id)}
            >
              <span>{item.eyebrow}</span>
              <b>{item.label}</b>
            </button>
          ))}
        </nav>
        <div className="dev-toolbar-section">
          <label className="theme-picker">Theme
            <select value={themeId} onChange={(event) => changeTheme(event.target.value)} disabled={themes.length === 0}>
              {themes.map((theme) => <option key={theme.id} value={theme.id}>{theme.name}</option>)}
            </select>
          </label>
        </div>
        <div className="dev-toolbar-section">
          <button onClick={() => dispatch(state.vehicle.ignition ? "ignition.off" : "ignition.on")}>
            {state.vehicle.ignition ? "Ignition off" : "Ignition on"}
          </button>
          <button onClick={() => simulationStore.reset()}>Reset session</button>
        </div>
        <div className="dev-toolbar-section">
          <button onClick={() => dispatch("fault.inject", { component: "rear-camera", fault: "stale-frame" })}>
            Inject camera fault
          </button>
          <button onClick={() => dispatch("fault.recover", { component: "rear-camera" })}>
            Recover camera
          </button>
        </div>
        <div className="dev-toolbar-boundary">
          <strong>Simulation boundary</strong>
          <p>Every reading, device, route, camera, and companion session is synthetic.</p>
        </div>
      </aside>
      <main>
        <header className="global-header">
          <div>
            <span className="device-kicker">MISSASI / BROWSER LAB</span>
            <h1>{modeLabel}</h1>
          </div>
          <div className="global-actions">
            <SassyAvatar mood={state.lifecycle === "ready" ? "idle" : "waking"} size="mini" />
          </div>
        </header>
        <div className="status-strip">
          <StatusPill label="Lifecycle" value={state.lifecycle} tone={state.lifecycle === "ready" ? "success" : "warning"} />
          <StatusPill label="Gateway" value={state.gateway.connection} />
          <StatusPill label="Vehicle" value={`${state.vehicle.gear} · ${state.vehicle.speedKph} km/h`} />
          <StatusPill label="Volume" value={`${state.controls.volume}%`} />
          <StatusPill label="Clock" value={`tick ${state.clock.tick}`} />
        </div>
        {mode === "os" ? <OsMode /> : mode === "companion" ? <CompanionMode /> : <LaboratoryMode mode={mode} />}
        <section className="event-log" aria-labelledby="event-log-title">
          <div className="panel-heading">
            <h2 id="event-log-title">Session events</h2>
            <span>{state.evidence.classification.toUpperCase()} · no hardware evidence promotion</span>
          </div>
          {state.diagnostics.slice(-4).reverse().map((entry) => (
            <div className="event-row" key={entry.id}>
              <span>{entry.sequence.toString().padStart(2, "0")}</span>
              <b>{entry.type}</b>
              <small>{entry.detail}</small>
            </div>
          ))}
        </section>
      </main>
    </div>
  );
}
