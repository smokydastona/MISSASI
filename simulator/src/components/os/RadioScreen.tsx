import { useState } from "react";
import type { ReactElement } from "react";
import { dispatch, useSimulationState } from "../../core/store";

const FM_PRESETS = [88.7, 94.3, 101.7, 106.5];
const AM_PRESETS = [540, 680, 860, 1020];

const BANDS = {
  FM: { min: 87.5, max: 108, step: 0.2, presets: FM_PRESETS, unit: "MHz" },
  AM: { min: 530, max: 1700, step: 10, presets: AM_PRESETS, unit: "kHz" },
} as const;

export function RadioScreen(): ReactElement {
  const state = useSimulationState();
  const [band, setBand] = useState<"FM" | "AM">("FM");
  const [frequencies, setFrequencies] = useState<{ FM: number; AM: number }>({ FM: 101.7, AM: 860 });
  const playing = state.media.source === "radio" && state.media.playing;
  const cfg = BANDS[band];
  const frequency = frequencies[band];

  const tune = (value: number): void => {
    const clamped = Math.min(cfg.max, Math.max(cfg.min, value));
    setFrequencies((prev) => ({ ...prev, [band]: clamped }));
    if (!playing) dispatch("media.play", { source: "radio" });
  };

  const switchBand = (next: "FM" | "AM"): void => {
    setBand(next);
    if (!playing) dispatch("media.play", { source: "radio" });
  };

  return (
    <section className="radio-screen radio-experience" aria-labelledby="radio-title">
      <div className="screen-intro">
        <div><span className="device-kicker">SYNTHETIC TUNER</span><h3 id="radio-title">{band} radio</h3></div>
        <span className={`status-dot ${playing ? "success" : ""}`}>{playing ? "On air" : "Standby"}</span>
      </div>
      <div className="radio-dial">
        <span className="radio-band">{band}</span>
        <strong>{band === "FM" ? frequency.toFixed(1) : Math.round(frequency)}</strong>
        <small>MISSASI DEMO · {cfg.unit} · signal {playing ? "82%" : "—"}</small>
        <div className="radio-ticks" aria-hidden="true">{Array.from({ length: 17 }, (_, index) => <i key={index} className={index === 8 ? "active" : ""} />)}</div>
      </div>
      <div className="radio-controls">
        <button onClick={() => switchBand(band === "FM" ? "AM" : "FM")}>Band: {band}</button>
        <button onClick={() => tune(frequency - cfg.step)}>Tune −</button>
        <button onClick={() => tune(frequency + cfg.step)}>Tune +</button>
        <button onClick={() => dispatch(playing ? "media.pause" : "media.play", { source: "radio" })}>{playing ? "Pause" : "Play"}</button>
      </div>
      <div className="radio-presets" aria-label="Radio presets">
        {cfg.presets.map((preset) => <button key={preset} className={frequency === preset ? "selected" : ""} onClick={() => tune(preset)}>{band === "FM" ? preset.toFixed(1) : preset}</button>)}
      </div>
      <p className="screen-note">RDS and signal strength are synthetic. No tuner hardware or broadcast service is connected.</p>
    </section>
  );
}
