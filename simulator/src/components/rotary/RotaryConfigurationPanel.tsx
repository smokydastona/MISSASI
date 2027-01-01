import type { ReactElement } from "react";
import type { SessionState } from "../../core/types";
import type { RotaryBoard } from "../../core/rotary";

interface RotaryConfigurationPanelProps {
  readonly state: SessionState;
  readonly onConfigure: (mode: "single" | "dual", primaryBoard: RotaryBoard, secondaryBoard: RotaryBoard) => void;
  readonly onDisconnect: (slotId: string, connected: boolean) => void;
}

export function RotaryConfigurationPanel({ state, onConfigure, onDisconnect }: RotaryConfigurationPanelProps): ReactElement {
  const configuration = state.rotary.configuration;
  const primary = configuration.slots[0];
  const secondary = configuration.slots[1];
  const secondaryBoard = secondary?.board ?? "waveshare-1.8";

  return (
    <section className="rotary-config-panel" aria-label="Rotary hardware configuration">
      <div>
        <span className="device-kicker">SIMULATED HARDWARE</span>
        <strong>Rotary configuration</strong>
        <small>Single is standard. Device status is synthetic.</small>
      </div>
      <div className="rotary-config-controls">
        <label>Mode
          <select value={configuration.mode} onChange={(event) => onConfigure(event.target.value as "single" | "dual", primary.board, secondaryBoard)}>
            <option value="single">Single rotary</option>
            <option value="dual">Dual rotary</option>
          </select>
        </label>
        <label>Primary board
          <select value={primary.board} onChange={(event) => onConfigure(configuration.mode, event.target.value as RotaryBoard, secondaryBoard)}>
            <option value="crowpanel-1.28">CrowPanel 1.28</option>
            <option value="waveshare-1.8">Waveshare 1.8</option>
            <option value="generic-esp32">Generic ESP32</option>
          </select>
        </label>
        {configuration.mode === "dual" && <label>Secondary board
          <select value={secondaryBoard} onChange={(event) => onConfigure("dual", primary.board, event.target.value as RotaryBoard)}>
            <option value="crowpanel-1.28">CrowPanel 1.28</option>
            <option value="waveshare-1.8">Waveshare 1.8</option>
            <option value="generic-esp32">Generic ESP32</option>
          </select>
        </label>}
      </div>
      <div className="rotary-device-list">
        {configuration.slots.map((slot) => <button key={slot.id} className={slot.connected ? "connected" : "disconnected"} onClick={() => onDisconnect(slot.id, !slot.connected)}>
          <b>{slot.id}</b><span>{slot.board}</span><small>{slot.connected ? "connected · tap to disconnect" : "disconnected · tap to reconnect"}</small>
        </button>)}
      </div>
    </section>
  );
}
