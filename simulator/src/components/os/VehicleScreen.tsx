import type { CSSProperties, ReactElement } from "react";
import { dispatch, useSimulationState } from "../../core/store";
import { SassyAvatar } from "../SassyAvatar";

function Gauge({ label, value, unit, percent, tone = "accent" }: { label: string; value: string; unit: string; percent: number; tone?: string }): ReactElement {
  return <div className={`vehicle-gauge ${tone}`}><div className="gauge-ring" style={{ "--gauge-progress": `${Math.max(0, Math.min(100, percent))}%` } as CSSProperties}><strong>{value}</strong><small>{unit}</small></div><span>{label}</span></div>;
}

export function VehicleScreen(): ReactElement {
  const state = useSimulationState();
  const speed = state.vehicle.speedKph;
  const reverse = state.vehicle.gear === "reverse";
  return (
    <section className="vehicle-screen vehicle-experience" aria-labelledby="vehicle-title">
      <div className="screen-intro"><div><span className="device-kicker">SYNTHETIC VEHICLE VIEW</span><h3 id="vehicle-title">Drive overview</h3></div><span className={`status-dot ${state.vehicle.ignition ? "success" : ""}`}>{state.vehicle.ignition ? "Ignition on" : "Parked"}</span></div>
      <div className="vehicle-primary"><div className="speedometer"><strong>{speed}</strong><span>km/h</span><i style={{ transform: `rotate(${speed * 1.8 - 90}deg)` }} /></div><div className="gear-selector"><span>Gear</span>{(["park", "reverse", "neutral", "drive"] as const).map((gear) => <button key={gear} className={state.vehicle.gear === gear ? "selected" : ""} onClick={() => dispatch("vehicle.gear", { gear })}>{gear.slice(0, 1).toUpperCase()}</button>)}</div></div>
      <div className="vehicle-gauges"><Gauge label="Battery" value={state.vehicle.batteryVoltage.toFixed(1)} unit="V" percent={(state.vehicle.batteryVoltage - 11) * 50} tone="success" /><Gauge label="Speed" value={String(speed)} unit="km/h" percent={speed * 2} /><Gauge label="Cabin" value="21" unit="°C" percent={52} tone="warning" /></div>
      <div className="vehicle-actions"><button onClick={() => dispatch(state.vehicle.ignition ? "ignition.off" : "ignition.on")}>{state.vehicle.ignition ? "Switch ignition off" : "Switch ignition on"}</button><button onClick={() => dispatch("control.rotate", { control: "volume_encoder", delta: 1 })}>Volume up</button></div>
      {reverse && <p className="screen-note warning-note">Reverse selected. Parking camera preview remains synthetic and independent from any dashcam recording.</p>}
      <div className="mascot-corner" aria-hidden="true">
        <SassyAvatar mood="warning" size="mini" />
      </div>
    </section>
  );
}
