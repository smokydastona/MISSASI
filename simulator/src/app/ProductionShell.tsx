import type { ReactElement, ReactNode } from "react";
import { BrandLockup } from "./brand";
import { SassyAvatar } from "../components/SassyAvatar";
import type { SessionState } from "../core/types";

interface DeveloperToolbarProps {
  open: boolean;
  onClose: () => void;
  themes: readonly { id: string; name: string }[];
  themeId: string;
  onThemeChange: (id: string) => void;
  mode: string;
  onModeChange: (mode: "os" | "companion" | "design" | "animation" | "engineering") => void;
  state: SessionState;
  onDispatch: (type: string, payload?: Record<string, unknown>) => void;
  onReset: () => void;
}

function DeveloperToolbar({
  open,
  onClose,
  themes,
  themeId,
  onThemeChange,
  mode,
  onModeChange,
  state,
  onDispatch,
  onReset,
}: DeveloperToolbarProps): ReactElement {
  if (!open) return <></>;
  return (
    <aside className="developer-toolbar" aria-label="Developer toolbar">
      <header className="toolbar-head">
        <div>
          <span className="toolbar-kicker">Developer</span>
          <strong>Simulation controls</strong>
        </div>
        <button className="icon-button" onClick={onClose} aria-label="Close developer toolbar">✕</button>
      </header>
      <div className="toolbar-body">
        <section className="toolbar-group">
          <span className="toolbar-label">Theme</span>
          <select
            className="toolbar-select"
            value={themeId}
            onChange={(event) => onThemeChange(event.target.value)}
            aria-label="Theme"
          >
            {themes.map((theme) => (
              <option key={theme.id} value={theme.id}>{theme.name}</option>
            ))}
          </select>
        </section>
        <section className="toolbar-group">
          <span className="toolbar-label">Workspace</span>
          <div className="toolbar-row">
            <button className={mode === "os" ? "selected" : ""} onClick={() => onModeChange("os")}>MISSASI OS</button>
            <button className={mode === "companion" ? "selected" : ""} onClick={() => onModeChange("companion")}>MISSASI Remote</button>
          </div>
          <div className="toolbar-row">
            <button className={mode === "design" ? "selected" : ""} onClick={() => onModeChange("design")}>Design Studio</button>
            <button className={mode === "animation" ? "selected" : ""} onClick={() => onModeChange("animation")}>Animation Lab</button>
          </div>
          <div className="toolbar-row">
            <button className={mode === "engineering" ? "selected" : ""} onClick={() => onModeChange("engineering")}>Engineering Lab</button>
          </div>
        </section>
        <section className="toolbar-group">
          <span className="toolbar-label">Session</span>
          <div className="toolbar-row">
            <button
              onClick={() => onDispatch(state.vehicle.ignition ? "ignition.off" : "ignition.on")}
            >
              {state.vehicle.ignition ? "Ignition off" : "Ignition on"}
            </button>
            <button onClick={onReset}>Reset session</button>
            <button onClick={() => onDispatch("boot.progress", { progress: 100 })} disabled={state.lifecycle !== "booting"}>Complete boot</button>
          </div>
        </section>
        <section className="toolbar-group">
          <span className="toolbar-label">Faults</span>
          <div className="toolbar-row">
            <button onClick={() => onDispatch("fault.inject", { component: "rear-camera", fault: "stale-frame" })}>
              Inject camera fault
            </button>
            <button onClick={() => onDispatch("fault.recover", { component: "rear-camera" })}>
              Recover camera
            </button>
          </div>
        </section>
        <p className="toolbar-boundary">
          Simulation boundary — every reading, device, route, camera, and companion session in this
          preview is synthetic. No hardware evidence is promoted.
        </p>
      </div>
    </aside>
  );
}

interface ProductionShellProps {
  children: ReactNode;
  developerOpen: boolean;
  onToggleDeveloper: () => void;
  toolbar: Omit<DeveloperToolbarProps, "open" | "onClose">;
}

export function ProductionShell({ children, developerOpen, onToggleDeveloper, toolbar }: ProductionShellProps): ReactElement {
  return (
    <div className={`production-shell ${developerOpen ? "developer-open" : ""}`}>
      <div className="shell-atmosphere" aria-hidden="true">
        <span className="atmosphere-orb atmosphere-orb-primary" />
        <span className="atmosphere-orb atmosphere-orb-secondary" />
        <span className="atmosphere-grain" />
      </div>
      <header className="shell-header">
        <BrandLockup compact />
        <div className="shell-header-center" aria-hidden="true">
          <SassyAvatar mood="idle" size="mini" />
        </div>
        <div className="shell-header-actions">
          <button
            className="developer-toggle"
            onClick={onToggleDeveloper}
            aria-expanded={developerOpen}
            aria-label="Toggle developer toolbar"
          >
            <span className="developer-toggle-dot" aria-hidden="true" />
            Developer
          </button>
        </div>
      </header>
      <main className="shell-main" id="main-content">
        {children}
      </main>
      <DeveloperToolbar open={developerOpen} onClose={onToggleDeveloper} {...toolbar} />
    </div>
  );
}
