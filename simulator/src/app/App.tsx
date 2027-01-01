import { useEffect, useLayoutEffect, useRef, useState } from "react";
import type { ReactElement } from "react";
import { simulationStore, useSimulationState } from "../core/store";
import { applyTheme, loadThemeManifest, type ThemeManifestEntry } from "../adapters/manifest";
import type { SessionEvent, SessionState, VehicleGear } from "../core/types";
import { StatusBadge } from "../components/primitives";
import { nextFrame } from "../modes/animation/catalog";
import { runScenarioStep, scenarioCatalog } from "../scenarios/runner";
import { decodePreferences, encodePreferences, type SimulatorPreferences } from "../core/persistence";
import { ProductionShell } from "./ProductionShell";
import { MediaScreen } from "../components/os/MediaScreen";
import { CameraScreen } from "../components/os/CameraScreen";
import { SassyAvatar } from "../components/SassyAvatar";
import { NavigationScreen } from "../components/os/NavigationScreen";
import { RadioScreen } from "../components/os/RadioScreen";
import { PhoneScreen } from "../components/os/PhoneScreen";
import { VehicleScreen } from "../components/os/VehicleScreen";
import { TrailsScreen, AircraftScreen, ShipsScreen, WeatherScreen, ClimateScreen, EnergyScreen, WaterScreen, LevelScreen, TrackScreen, LightsScreen, AmbientScreen, PicturesScreen, VideosScreen, SettingsScreen } from "../components/os/DedicatedApps";
import { RotaryDisplay } from "../components/rotary/RotaryDisplay";
import { RotaryConfigurationPanel } from "../components/rotary/RotaryConfigurationPanel";
import type { RotaryContext } from "../components/rotary/rotaryFaces";
import type { RotaryRole } from "../core/rotary";
import "../styles/app.css";

type Mode = "os" | "companion" | "design" | "animation" | "engineering";

function dispatch(type: SessionEvent["type"], payload: Record<string, unknown> = {}): void {
  simulationStore.dispatch({ type, payload });
}

function roleForRotaryContext(context: RotaryContext): RotaryRole {
  if (context === "home") return "launcher";
  if (context === "media") return "media";
  if (context === "radio") return "radio";
  if (context === "navigation") return "navigation";
  if (context === "climate") return "climate";
  if (context === "phone") return "phone";
  if (context === "cameras") return "cameras";
  if (context === "vehicle") return "vehicle";
  return "automatic";
}

function rotaryContextForSlot(state: SessionState, slotId: string, fallback: RotaryContext): RotaryContext {
  const preferredRole = roleForRotaryContext(fallback);
  if (state.rotary.configuration.assignments[preferredRole] === slotId) return fallback;
  const role = (Object.entries(state.rotary.configuration.assignments).find(([, assignedSlot]) => assignedSlot === slotId)?.[0] ?? "automatic") as RotaryRole;
  return role === "launcher" ? "home" : role === "automatic" ? fallback : role as RotaryContext;
}

function StatusPill({ label, value, tone = "neutral" }: { label: string; value: string; tone?: string }): ReactElement {
  return <span className={`status-pill ${tone}`}><b>{label}</b>{value}</span>;
}

function LiveClock(): ReactElement {
  const [time, setTime] = useState(() => new Date());
  useEffect(() => {
    const timer = window.setInterval(() => setTime(new Date()), 1000);
    return () => window.clearInterval(timer);
  }, []);
  const hours = String(time.getHours()).padStart(2, "0");
  const minutes = String(time.getMinutes()).padStart(2, "0");
  const seconds = String(time.getSeconds()).padStart(2, "0");
  return (
    <span
      className="status-pill"
      aria-live="polite"
      aria-label={`System clock ${hours}:${minutes}:${seconds}`}
    >
      <b>Clock</b>{hours}:{minutes}:{seconds}
    </span>
  );
}

const GEARS: VehicleGear[] = ["park", "reverse", "neutral", "drive"];

function FooterGearSelector({ currentGear }: { currentGear: VehicleGear }): ReactElement {
  return (
    <div className="footer-gear" role="group" aria-label="Gear selector">
      {GEARS.map((gear) => (
        <button
          key={gear}
          className={`gear-chip ${currentGear === gear ? "selected" : ""}`}
          onClick={() => dispatch("vehicle.gear", { gear })}
          aria-pressed={currentGear === gear}
          aria-label={`Select ${gear} gear`}
        >
          {gear.slice(0, 1).toUpperCase()}
        </button>
      ))}
    </div>
  );
}

function FooterVolumeControl({ volume }: { volume: number }): ReactElement {
  return (
    <div className="footer-volume" role="group" aria-label="Volume control">
      <button
        onClick={() => dispatch("control.rotate", { control: "volume_encoder", delta: -5 })}
        aria-label="Decrease volume by 5"
      >−</button>
      <span className="volume-value" aria-live="polite">{volume}%</span>
      <button
        onClick={() => dispatch("control.rotate", { control: "volume_encoder", delta: 5 })}
        aria-label="Increase volume by 5"
      >+
      </button>
    </div>
  );
}

function OsMode(): ReactElement {
  const state = useSimulationState();
  const app = state.os.screen || "home";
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
  const apps = ["home", "navigation", "media", "radio", "phone", "cameras", "vehicle", "trails", "aircraft", "ships", "weather", "climate", "energy", "water", "level", "track", "lights", "ambient", "pictures", "videos", "settings"];
  const rotaryContext = (apps.includes(app) ? app : "home") as RotaryContext;
  const title = app === "home" ? "MISSASI OS" : app[0].toUpperCase() + app.slice(1);
  const content = app === "navigation" ? (
    <NavigationScreen />
  ) : app === "media" ? (
    <MediaScreen />
  ) : app === "radio" ? (
    <RadioScreen />
  ) : app === "phone" ? (
    <PhoneScreen />
  ) : app === "cameras" || state.os.screen === "camera-rear" ? (
    <CameraScreen />
  ) : app === "trails" ? (
    <TrailsScreen />
  ) : app === "aircraft" ? (
    <AircraftScreen />
  ) : app === "ships" ? (
    <ShipsScreen />
  ) : app === "weather" ? (
    <WeatherScreen />
  ) : app === "climate" ? (
    <ClimateScreen />
  ) : app === "energy" ? (
    <EnergyScreen />
  ) : app === "water" ? (
    <WaterScreen />
  ) : app === "level" ? (
    <LevelScreen />
  ) : app === "track" ? (
    <TrackScreen />
  ) : app === "lights" ? (
    <LightsScreen />
  ) : app === "ambient" ? (
    <AmbientScreen />
  ) : app === "pictures" ? (
    <PicturesScreen />
  ) : app === "videos" ? (
    <VideosScreen />
  ) : app === "settings" ? (
    <SettingsScreen />
  ) : app === "vehicle" ? (
    <VehicleScreen />
  ) : (
    <>
      <div className="home-hero">
        <div className="hero-copy">
          <span className="device-kicker">SASSYGLASS / SIMULATED DRIVE</span>
          <h3>{state.lifecycle === "ready" ? "Ready for a little adventure." : "Good morning, gorgeous."}</h3>
          <p>MISSASI OS is a safe, synthetic preview of the head-unit experience. Nothing here controls a vehicle.</p>
          <div className="home-actions">
            <button onClick={() => dispatch("route.set", { route: "navigation" })}>Plan a route</button>
            <button onClick={() => dispatch("route.set", { route: "media" })}>Play something nice</button>
          </div>
        </div>
        <SassyAvatar mood={state.lifecycle === "ready" ? "happy" : "waking"} size="standard" />
      </div>
      <div className="home-tiles" aria-label="Drive overview">
        <button className="home-tile home-tile-route" onClick={() => dispatch("route.set", { route: "navigation" })}>
          <span className="tile-icon" aria-hidden="true">⌁</span>
          <span><b>Demo route</b><small>{state.navigation.status === "navigating" ? "On the way to Demo overlook" : "No destination set"}</small></span>
        </button>
        <button className="home-tile home-tile-media" onClick={() => dispatch("route.set", { route: "media" })}>
          <span className="tile-icon" aria-hidden="true">♪</span>
          <span><b>{state.media.playing ? "Now playing" : "Media ready"}</b><small>{state.media.playing ? "SoundHelix demonstration audio" : "Choose a source"}</small></span>
        </button>
        <button className="home-tile home-tile-vehicle" onClick={() => dispatch("route.set", { route: "vehicle" })}>
          <span className="tile-icon" aria-hidden="true">◌</span>
          <span><b>{state.vehicle.gear.toUpperCase()}</b><small>{state.vehicle.speedKph} km/h · {state.vehicle.batteryVoltage.toFixed(1)} V</small></span>
        </button>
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
        <nav className="tab-row app-launcher" aria-label="Head unit applications">
          {apps.map((item) => (
            <button key={item} className={app === item ? "selected" : ""} onClick={() => dispatch("route.set", { route: item })}>
              {item}
            </button>
          ))}
        </nav>
        <div className="head-unit-screen">{content}</div>
        <footer className="device-footer">
          <FooterGearSelector currentGear={state.vehicle.gear} />
          <FooterVolumeControl volume={state.controls.volume} />
          <LiveClock />
          <span className="simulated-label compact-sim-label">SIMULATED</span>
        </footer>
      </div>
      <div className={`rotary-stage rotary-stage-${state.rotary.configuration.mode}`}>
        {state.rotary.configuration.slots.map((slot, index) => {
          const slotContext = rotaryContextForSlot(state, slot.id, rotaryContext);
          return <RotaryDisplay
            key={slot.id}
            state={state}
            side={index === 0 ? "left" : "right"}
            connected={slot.connected}
            context={slotContext}
            onContextChange={(context) => {
              if (apps.includes(context)) {
                dispatch("route.set", { route: context });
                dispatch("rotary.assign", { role: roleForRotaryContext(context), slotId: slot.id });
              }
            }}
            onRotate={(delta) => dispatch("control.rotate", { control: slotContext === "media" ? "volume_encoder" : "menu_encoder", delta })}
            onAction={(action) => {
              if (action === "back") dispatch("route.set", { route: "home" });
              else if (action === "press" && slotContext === "media") dispatch(state.media.playing ? "media.pause" : "media.play", { source: state.media.source });
              else if (action === "press" && slotContext === "navigation") dispatch(state.navigation.status === "idle" ? "navigation.start" : "navigation.cancel");
              else if (action === "press" && slotContext === "cameras") dispatch("camera.select", { source: state.os.camera.source === "rear" ? "front" : "rear" });
            }}
          />;
        })}
      </div>
      <RotaryConfigurationPanel
        state={state}
        onConfigure={(mode, primaryBoard, secondaryBoard) => dispatch("rotary.configure", { mode, primaryBoard, secondaryBoard })}
        onDisconnect={(slotId, connected) => dispatch("rotary.connection", { slotId, connected })}
      />
    </section>
  );
}

function CompanionMode(): ReactElement {
  const state = useSimulationState();
  const tab = state.companion.screen;
  const tabs = ["status", "health", "assistant", "diagnostics", "recovery", "more"] as const;
  return (
    <section className="companion-panel" aria-labelledby="remote-title">
      <div className="phone-frame">
        <header>
          <span className="device-kicker">SIMULATED ANDROID COMPANION</span>
          <h2 id="remote-title">MISSASI Remote</h2>
        </header>
        <nav className="tab-row" aria-label="Remote tabs">
          {tabs.map((item) => (
            <button key={item} className={tab === item ? "selected" : ""} onClick={() => dispatch("companion.screen", { screen: item })}>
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
          {tab === "status" && <><p>Secure gateway status and pairing controls.</p><div className="state-card"><strong>Pairing</strong><small>{state.companion.pairing.replaceAll("-", " ")}</small></div></>}
          {tab === "health" && <div className="state-card"><strong>System health</strong><small>Gateway {state.gateway.connection} · battery {state.vehicle.batteryVoltage.toFixed(2)} V · {state.diagnostics.length} events recorded</small></div>}
          {tab === "assistant" && <div className="state-card"><strong>Assistant</strong><small>Offline synthetic assistant. Ask about vehicle status, pairing, or recovery.</small><input aria-label="Assistant question" placeholder="Ask MISSASI…" /></div>}
          {tab === "diagnostics" && <div className="state-card"><strong>Diagnostics history</strong><small>{state.diagnostics.slice(-4).map((entry) => `${entry.type}: ${entry.detail}`).join(" · ") || "No diagnostic events"}</small></div>}
          {tab === "recovery" && <div className="state-card"><strong>Recovery center</strong><small>Reconnect gateway or return the simulator to a known clean session.</small></div>}
          {tab === "more" && <div className="state-card"><strong>Device management</strong><small>Connection expiry, local unpairing and security boundaries are represented in this simulator.</small></div>}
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
  type MeasurableElement = { scrollWidth: number; clientWidth: number; scrollHeight: number; clientHeight: number };
  const [state, setState] = useState("default");
  const states = ["default", "focused", "selected", "disabled", "loading", "error", "offline", "not-verified"];
  const viewports: Record<string, { width: number; height: number }> = {
    "800 × 480": { width: 800, height: 480 },
    "1024 × 600": { width: 1024, height: 600 },
    "1280 × 720": { width: 1280, height: 720 },
    "Small Android phone": { width: 360, height: 800 },
    Tablet: { width: 768, height: 1024 },
  };
  const [viewport, setViewport] = useState("1024 × 600");
  const [overflow, setOverflow] = useState("Not measured");
  const previewRef = useRef<MeasurableElement | null>(null);
  const dimensions = viewports[viewport];
  useLayoutEffect(() => {
    const element = previewRef.current;
    if (!element) return;
    setOverflow(element.scrollWidth > element.clientWidth || element.scrollHeight > element.clientHeight ? "Overflow detected" : "No overflow");
  }, [viewport, state]);
  return (
    <section className="lab-panel" aria-labelledby="design-title">
      <div className="panel-heading"><div><span className="device-kicker">CANONICAL SASSYGLASS TOKENS</span><h2 id="design-title">Design Studio</h2></div><StatusPill label="Theme" value="Live" tone="success" /></div>
      <div className="studio-layout">
        <article className="lab-card studio-preview-card"><div className="panel-heading"><h3>Live component playground</h3><span>{overflow}</span></div><div ref={(node) => { previewRef.current = node; }} className={`studio-preview state-${state}`} style={{ width: `${Math.min(dimensions.width, 720)}px`, height: `${Math.min(dimensions.height, 440)}px` }}><span className="device-kicker">SASSYGLASS / PREVIEW</span><h3>Good things take you places.</h3><p>Real component state, real viewport dimensions and real measured overflow.</p><button disabled={state === "disabled"} aria-busy={state === "loading"}>{state === "loading" ? "Loading…" : state === "error" ? "Try again" : "Test control"}</button><StatusBadge state={state as never} /></div></article>
        <div className="studio-controls"><article className="lab-card"><span className="card-index">01</span><h3>Component state</h3><select value={state} onChange={(event) => setState(event.target.value)} aria-label="Component state">{states.map((item) => <option key={item}>{item}</option>)}</select></article><article className="lab-card"><span className="card-index">02</span><h3>Viewport lab</h3><select value={viewport} onChange={(event) => setViewport(event.target.value)} aria-label="Preview viewport">{Object.keys(viewports).map((item) => <option key={item}>{item}</option>)}</select><p>{dimensions.width} × {dimensions.height} CSS pixels</p><button onClick={() => setOverflow("Measured: " + (previewRef.current && (previewRef.current.scrollWidth > previewRef.current.clientWidth || previewRef.current.scrollHeight > previewRef.current.clientHeight) ? "overflow detected" : "no overflow"))}>Measure overflow</button></article><article className="lab-card"><span className="card-index">03</span><h3>Evidence boundary</h3><p>Browser preview changes never promote camera, vehicle, display or gateway evidence.</p><StatusBadge state="not-verified" label="Hardware not verified" /></article></div>
      </div>
    </section>
  );
}

function AnimationLabMode(): ReactElement {
  const [animations, setAnimations] = useState<Array<{ id: string; frames: number }>>([]);
  const [animation, setAnimation] = useState("");
  const [frame, setFrame] = useState(0);
  const [looping, setLooping] = useState(true);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [onionSkin, setOnionSkin] = useState(false);
  const [comparisonFrame, setComparisonFrame] = useState<number | null>(null);
  const [reducedMotion, setReducedMotion] = useState(false);
  const [manifest, setManifest] = useState<{ scenes: Array<Record<string, unknown>>; total_scenes: number } | null>(null);
  const selected = animations.find((item) => item.id === animation);
  const frameCount = selected?.frames ?? 1;
  const altAnimation = reducedMotion && selected ? `${selected.id}-reduced` : "";
  const altSelected = altAnimation ? animations.find((item) => item.id === altAnimation) : null;
  const altFrameCount = altSelected?.frames ?? 1;

  useEffect(() => {
    fetch(`${import.meta.env.BASE_URL}generated/animation-index.json`).then((response) => response.json()).then((data: { scenes?: Array<Record<string, unknown>> }) => {
      const discovered = (data.scenes ?? []).flatMap((scene) => {
        const id = typeof scene.scene_id === "string" ? scene.scene_id : "";
        const frames = typeof scene.frame_count === "number" ? scene.frame_count : 0;
        return id && frames > 0 ? [{ id, frames }] : [];
      });
      setAnimations(discovered);
      if (discovered.length && !discovered.some((item) => item.id === animation)) setAnimation(discovered[0].id);
    }).catch(() => setAnimations([]));
  }, [animation]);

  useEffect(() => {
    fetch(`${import.meta.env.BASE_URL}generated/animation-index.json`).then((response) => response.json()).then((data: { scenes: Array<Record<string, unknown>>; total_scenes: number }) => {
      setManifest(data);
    }).catch(() => setManifest(null));
  }, []);

  useEffect(() => {
    if (!playing) return;
    const count = reducedMotion && altSelected ? altFrameCount : frameCount;
    const timer = window.setInterval(() => setFrame((current) => nextFrame(current, count, looping)), 450 / speed);
    return () => window.clearInterval(timer);
  }, [frameCount, altFrameCount, looping, playing, speed, reducedMotion, altSelected]);

  const advance = (): void => {
    const count = reducedMotion && altSelected ? altFrameCount : frameCount;
    setFrame((current) => nextFrame(current, count, looping));
  };

  const framePath = (animId: string, f: number): string => `${import.meta.env.BASE_URL}generated/assets/animations/${animId}/frame-${f.toString().padStart(2, "0")}.png`;
  const activeFrameCount = reducedMotion && altSelected ? altFrameCount : frameCount;
  const activeId = reducedMotion && altSelected ? altAnimation : animation;

  if (!manifest) {
    return (
      <section className="lab-panel" aria-labelledby="animation-title">
        <div className="panel-heading"><div><span className="device-kicker">ANIMATION LAB</span><h2 id="animation-title">Miss Sassy Animation Lab</h2></div><StatusPill label="Loading" value="Manifest…" tone="neutral" /></div>
        <p>Loading animation manifest…</p>
      </section>
    );
  }

  const byScreen = (manifest.scenes as Array<Record<string, unknown>>).reduce((acc: Record<string, Array<Record<string, unknown>>>, scene) => {
    const screen = String(scene.screen ?? "unknown");
    (acc[screen] ??= []).push(scene);
    return acc;
  }, {});

  return (
    <section className="lab-panel" aria-labelledby="animation-title">
      <div className="panel-heading"><div><span className="device-kicker">MANIFEST-DISCOVERED PLAYER</span><h2 id="animation-title">Miss Sassy Animation Lab</h2></div><StatusPill label="Approval" value="Draft" tone="warning" /></div>
      <div className="animation-lab">
        <div className="animation-browsers">
          <div className="animation-browser">
            <h3>Scene Browser ({manifest.total_scenes})</h3>
            <div className="browser-list">
              {Object.entries(byScreen).map(([screen, scenes]) => (
                <div key={screen} className="browser-group">
                  <strong>{screen}</strong>
                  {scenes.map((scene) => (
                    <button
                      key={String(scene.scene_id)}
                      className={activeId === String(scene.scene_id) ? "selected" : ""}
                      onClick={() => { setAnimation(String(scene.scene_id)); setFrame(0); setPlaying(false); setReducedMotion(false); }}
                    >
                      {String(scene.scene_id)} · {String((scene as Record<string, unknown>).frame_count)} frames · {String((scene as Record<string, unknown>).costume_id)}
                    </button>
                  ))}
                </div>
              ))}
            </div>
          </div>
          <div className="animation-browser">
            <h3>Costume Wardrobe</h3>
            <div className="browser-list">
              {[
                "costume-signature-headphones",
                "costume-dj",
                "costume-explorer",
                "costume-mechanic",
                "costume-photographer",
                "costume-parking-attendant",
                "costume-detective",
                "costume-repair-technician",
                "costume-artist",
                "costume-animator",
                "costume-scientist",
                "costume-security-officer",
                "costume-telephone-operator",
                "costume-aviator",
                "costume-sailor",
                "costume-meteorologist",
                "costume-electrician",
                "costume-power-engineer",
                "costume-plumber",
                "costume-construction-worker",
                "costume-film-director",
                "costume-seasonal",
                "costume-raincoat",
                "costume-winter",
                "costume-pyjamas",
              ].map((costume) => (
                <button key={costume} className={selected && String(selected.id).includes(costume) ? "selected" : ""} onClick={() => setFrame(0)}>
                  {costume.replace("costume-", "").replace(/-/g, " ")}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="animation-stage">
          {activeId && (
            <>
              <div className="stage-frame">
                {onionSkin && frame > 0 && <img src={framePath(activeId, frame - 1)} className="onion-skin" alt="Onion skin previous" />}
                {comparisonFrame !== null && <img src={framePath(activeId, comparisonFrame)} className="comparison-frame" alt="Comparison frame" />}
                <img src={framePath(activeId, frame)} alt={`Miss Sassy animation frame ${frame + 1} of ${activeFrameCount}`} />
                {onionSkin && frame < activeFrameCount - 1 && <img src={framePath(activeId, frame + 1)} className="onion-skin" alt="Onion skin next" />}
                <span className="frame-label">FRAME {frame + 1} / {activeFrameCount}</span>
                <span className="frame-label">{reducedMotion ? "REDUCED MOTION" : "FULL MOTION"}</span>
              </div>
            </>
          )}
        </div>

        <div className="animation-controls">
          <label>Animation<select value={activeId} onChange={(event) => { setAnimation(event.target.value); setFrame(0); setPlaying(false); setReducedMotion(false); }}>{animations.map((item) => <option key={item.id} value={item.id}>{item.id} · {item.frames} frames</option>)}</select></label>
          <label>Timeline<input type="range" min="0" max={Math.max(0, activeFrameCount - 1)} value={frame} onChange={(event) => setFrame(Number(event.target.value))} /></label>
          <label>Comparison<input type="range" min="0" max={Math.max(0, activeFrameCount - 1)} value={comparisonFrame ?? -1} onChange={(event) => setComparisonFrame(Number(event.target.value) || null)} /></label>
          <label>Speed<select value={speed} onChange={(event) => setSpeed(Number(event.target.value))}><option value="0.25">0.25×</option><option value="0.5">0.5×</option><option value="1">1×</option><option value="2">2×</option></select></label>
          <label><input type="checkbox" checked={looping} onChange={(event) => setLooping(event.target.checked)} /> Loop playback</label>
          <label><input type="checkbox" checked={onionSkin} onChange={(event) => setOnionSkin(event.target.checked)} /> Onion skinning</label>
          <label><input type="checkbox" checked={reducedMotion} onChange={(event) => { setReducedMotion(event.target.checked); setFrame(0); setPlaying(false); }} /> Reduced motion</label>
          <div className="global-actions"><button onClick={() => setPlaying((value) => !value)}>{playing ? "Pause" : "Play"}</button><button onClick={advance}>Next frame</button><button onClick={() => { setFrame(0); setPlaying(false); }}>Restart</button></div>
        </div>
      </div>

      <div className="animation-provenance">
        <h3>Asset Provenance</h3>
        {activeId && manifest && (manifest.scenes as Array<Record<string, unknown>>).find((scene) => String(scene.scene_id) === activeId) && (
          <div className="provenance-card">
            <p><strong>Scene:</strong> {activeId}</p>
            <p><strong>Character:</strong> miss-sassy</p>
            <p><strong>Costume:</strong> {String((manifest.scenes as Array<Record<string, unknown>>).find((scene) => String(scene.scene_id) === activeId)?.costume_id ?? "—")}</p>
            <p><strong>Screen:</strong> {String((manifest.scenes as Array<Record<string, unknown>>).find((scene) => String(scene.scene_id) === activeId)?.screen ?? "—")}</p>
            <p><strong>Event:</strong> {String((manifest.scenes as Array<Record<string, unknown>>).find((scene) => String(scene.scene_id) === activeId)?.event ?? "—")}</p>
            <p><strong>Frame count:</strong> {activeFrameCount}</p>
            <p><strong>Timing:</strong> {activeFrameCount} frames @ 24 fps</p>
            <p><strong>Loop:</strong> {String((manifest.scenes as Array<Record<string, unknown>>).find((scene) => String(scene.scene_id) === activeId)?.loop ?? false)}</p>
            <p><strong>Reduced-motion alternative:</strong> {String((manifest.scenes as Array<Record<string, unknown>>).find((scene) => String(scene.scene_id) === activeId)?.reduced_motion_alternative ?? "none")}</p>
            <p><strong>Approval status:</strong> draft</p>
            <p><strong>Licensing:</strong> MISSASI-original</p>
            <p><strong>Resource version:</strong> 1.0.0</p>
          </div>
        )}
      </div>

      <p className="lab-disclaimer">The catalogue is discovered from the generated manifest. Editable master assets are preserved in MISSASI/assets/master/. Visual approval remains external. Foundation art sequences are pending owner-approved production artwork.</p>
    </section>
  );
}

function EngineeringLabMode(): ReactElement {
  const state = useSimulationState();
  const [scenarioId, setScenarioId] = useState("reverse-parking");
  const [step, setStep] = useState(0);
  const [lastOutcome, setLastOutcome] = useState("pending");
  const [faultComponent, setFaultComponent] = useState("rear-camera");
  const scenario = scenarioCatalog.find((item) => item.id === scenarioId) ?? scenarioCatalog[0];
  const runStep = (): void => {
    if (step >= scenario.events.length) return;
    const preview = runScenarioStep(state, scenario, step);
    const next = scenario.events[step];
    dispatch(next.type, { ...next.payload });
    setStep(preview.nextIndex);
    setLastOutcome(preview.outcome);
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
            onChange={(event) => { setScenarioId(event.target.value); setStep(0); setLastOutcome("pending"); }}
          >
            {scenarioCatalog.map((item) => (
              <option key={item.id} value={item.id}>{item.title}</option>
            ))}
          </select>
          <p>Step {step} of {scenario.events.length}. Seed {state.clock.seed}; logical results are reproducible.</p><StatusPill label="Last transition" value={lastOutcome} tone={lastOutcome === "rejected" ? "warning" : lastOutcome === "applied" ? "success" : "neutral"} />
          <div className="global-actions">
            <button onClick={runStep} disabled={step >= scenario.events.length}>
              Run next step
            </button>
            <button onClick={() => { simulationStore.reset(); setStep(0); setLastOutcome("pending"); }}>Reset session and steps</button>
          </div>
        </article>
        <article className="lab-card">
          <span className="card-index">02</span>
          <h3>Hardware inventory</h3>
          <p>
            {Object.entries(state.hardware.components).filter(([, item]) => item.connected).length} connected
            of {Object.keys(state.hardware.components).length} virtual components.
          </p>
          <div className="hardware-inventory">{Object.entries(state.hardware.components).map(([name, item]) => <div className="hardware-row" key={name}><span><b>{name}</b><small>{item.evidence}</small></span><StatusPill label="" value={item.fault ?? (item.connected ? "ready" : item.available ? "offline" : "unavailable")} tone={item.fault ? "warning" : item.connected ? "success" : "neutral"} /></div>)}</div>
        </article>
        <article className="lab-card">
          <span className="card-index">03</span>
          <h3>Fault injection</h3>
          <p>Camera and gateway faults remain synthetic and cannot alter physical recording or vehicle behavior.</p>
          <select value={faultComponent} onChange={(event) => setFaultComponent(event.target.value)} aria-label="Fault component">{Object.keys(state.hardware.components).map((name) => <option key={name}>{name}</option>)}</select>
          <button onClick={() => dispatch("fault.inject", { component: faultComponent, fault: "deterministic-fault" })}>Inject fault</button>
          <button onClick={() => dispatch("fault.recover", { component: faultComponent })}>Recover selected</button>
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
    if (saved) setThemeId(saved.themeId);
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

  return (
    <ProductionShell
      developerOpen={devToolbarOpen}
      onToggleDeveloper={() => setDevToolbarOpen((open) => !open)}
      toolbar={{
        themes,
        themeId,
        onThemeChange: changeTheme,
        mode,
        onModeChange: setMode,
        state,
        onDispatch: (type, payload) => dispatch(type as SessionEvent["type"], payload),
        onReset: () => simulationStore.reset(),
      }}
    >
      <div className={`workspace workspace-${mode}`}>
        {mode === "os" ? <OsMode /> : mode === "companion" ? <CompanionMode /> : <LaboratoryMode mode={mode} />}
      </div>
    </ProductionShell>
  );
}
