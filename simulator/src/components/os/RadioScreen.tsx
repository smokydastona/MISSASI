import { useState } from "react";
import type { ReactElement } from "react";
import { dispatch, useSimulationState } from "../../core/store";
import { SassyAvatar } from "../SassyAvatar";

const PRESETS = [88.7, 94.3, 101.7, 106.5];

export function RadioScreen(): ReactElement {
  const state = useSimulationState();
  const [frequency, setFrequency] = useState(101.7);
  const [band, setBand] = useState<"FM" | "AM">("FM");
  const playing = state.media.source === "radio" && state.media.playing;

  const tune = (value: number): void => {
    setFrequency(value);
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
        <strong>{frequency.toFixed(1)}</strong>
        <small>MISSASI DEMO · signal {playing ? "82%" : "—"}</small>
        <div className="radio-ticks" aria-hidden="true">{Array.from({ length: 17 }, (_, index) => <i key={index} className={index === 8 ? "active" : ""} />)}</div>
      </div>
      <div className="radio-controls">
        <button onClick={() => setBand(band === "FM" ? "AM" : "FM")}>Band: {band}</button>
        <button onClick={() => tune(Math.max(87.5, frequency - .2))}>Tune −</button>
        <button onClick={() => tune(Math.min(108, frequency + .2))}>Tune +</button>
        <button onClick={() => dispatch(playing ? "media.pause" : "media.play", { source: "radio" })}>{playing ? "Pause" : "Play"}</button>
      </div>
      <div className="radio-presets" aria-label="Radio presets">
        {PRESETS.map((preset) => <button key={preset} className={frequency === preset ? "selected" : ""} onClick={() => tune(preset)}>{preset.toFixed(1)}</button>)}
      </div>
      <p className="screen-note">RDS and signal strength are synthetic. No tuner hardware or broadcast service is connected.</p>
      <div className="mascot-corner" aria-hidden="true">
        <SassyAvatar mood="happy" size="mini" />
      </div>
    </section>
  );
}
