import type { SessionState } from "../../core/types";

export type RotaryContext =
  | "home"
  | "media"
  | "radio"
  | "navigation"
  | "climate"
  | "phone"
  | "cameras"
  | "vehicle"
  | "lighting"
  | "ambient"
  | "settings"
  | "notifications"
  | "diagnostics"
  | "lifecycle"
  | "standby"
  | "recovery";

export interface RotaryFace {
  readonly id: RotaryContext;
  readonly label: string;
  readonly value: string;
  readonly unit: string;
  readonly sub: string;
  readonly icon: string;
  readonly costume: string;
  readonly mascotPlacement: "lower-right" | "lower-left" | "edge";
  readonly gauge: {
    readonly kind: "ramp" | "split" | "dots" | "select" | "none";
    readonly position: number;
    readonly steps: number;
    readonly color: "accent" | "heat" | "cool" | "warning";
  };
}

export const rotaryFaceCatalog: readonly RotaryFace[] = [
  { id: "home", label: "MISSASI", value: "READY", unit: "", sub: "Turn to choose", icon: "sparkles", costume: "costume-artist", mascotPlacement: "lower-right", gauge: { kind: "dots", position: 0, steps: 5, color: "accent" } },
  { id: "media", label: "MEDIA", value: "35", unit: "%", sub: "Volume · local", icon: "headphones", costume: "costume-signature-headphones", mascotPlacement: "lower-right", gauge: { kind: "ramp", position: 35, steps: 100, color: "accent" } },
  { id: "radio", label: "FM RADIO", value: "101.7", unit: "MHz", sub: "Synthetic tuner", icon: "radio", costume: "costume-dj", mascotPlacement: "lower-left", gauge: { kind: "split", position: 8, steps: 16, color: "cool" } },
  { id: "navigation", label: "NAVIGATION", value: "—", unit: "km", sub: "No destination", icon: "map", costume: "costume-explorer", mascotPlacement: "lower-right", gauge: { kind: "select", position: 2, steps: 5, color: "cool" } },
  { id: "climate", label: "CLIMATE", value: "72", unit: "°F", sub: "Auto · cabin", icon: "thermometer", costume: "costume-seasonal", mascotPlacement: "lower-left", gauge: { kind: "split", position: 6, steps: 12, color: "heat" } },
  { id: "phone", label: "PHONE", value: "READY", unit: "", sub: "Bluetooth idle", icon: "phone", costume: "costume-telephone-operator", mascotPlacement: "lower-right", gauge: { kind: "dots", position: 0, steps: 3, color: "accent" } },
  { id: "cameras", label: "CAMERAS", value: "FRONT", unit: "", sub: "Parking view", icon: "camera", costume: "costume-photographer", mascotPlacement: "lower-left", gauge: { kind: "select", position: 0, steps: 3, color: "cool" } },
  { id: "vehicle", label: "VEHICLE", value: "P", unit: "", sub: "0 km/h · 12.6 V", icon: "car", costume: "costume-mechanic", mascotPlacement: "lower-right", gauge: { kind: "dots", position: 0, steps: 4, color: "accent" } },
  { id: "lighting", label: "LIGHTING", value: "AUTO", unit: "", sub: "Brightness · 80%", icon: "sparkles", costume: "costume-artist", mascotPlacement: "lower-right", gauge: { kind: "ramp", position: 8, steps: 10, color: "accent" } },
  { id: "ambient", label: "AMBIENT", value: "SUNSET", unit: "", sub: "Breathing scene", icon: "sparkles", costume: "costume-artist", mascotPlacement: "lower-right", gauge: { kind: "select", position: 1, steps: 4, color: "accent" } },
  { id: "settings", label: "SETTINGS", value: "READY", unit: "", sub: "Rotary preferences", icon: "settings", costume: "costume-repair-technician", mascotPlacement: "lower-right", gauge: { kind: "none", position: 0, steps: 0, color: "accent" } },
  { id: "notifications", label: "ALERTS", value: "0", unit: "", sub: "No unread alerts", icon: "settings", costume: "costume-security-officer", mascotPlacement: "lower-right", gauge: { kind: "dots", position: 0, steps: 3, color: "accent" } },
  { id: "diagnostics", label: "DIAGNOSTICS", value: "OK", unit: "", sub: "Virtual hardware", icon: "settings", costume: "costume-repair-technician", mascotPlacement: "lower-right", gauge: { kind: "none", position: 0, steps: 0, color: "accent" } },
  { id: "lifecycle", label: "LIFECYCLE", value: "READY", unit: "", sub: "Boot and standby", icon: "moon", costume: "costume-pyjamas", mascotPlacement: "edge", gauge: { kind: "none", position: 0, steps: 0, color: "accent" } },
  { id: "standby", label: "STANDBY", value: "SLEEP", unit: "", sub: "Press to wake", icon: "moon", costume: "costume-pyjamas", mascotPlacement: "edge", gauge: { kind: "none", position: 0, steps: 0, color: "accent" } },
  { id: "recovery", label: "RECOVERY", value: "READY", unit: "", sub: "synthetic diagnostics", icon: "settings", costume: "costume-repair-technician", mascotPlacement: "lower-right", gauge: { kind: "none", position: 0, steps: 0, color: "warning" } },
];

export function getRotaryFace(context: RotaryContext, state: SessionState): RotaryFace {
  const base = rotaryFaceCatalog.find((face) => face.id === context) ?? rotaryFaceCatalog[0];
  if (context === "media") {
    return { ...base, value: String(state.controls.volume), sub: state.media.playing ? `Playing · track ${state.media.track + 1}` : "Paused · local" };
  }
  if (context === "navigation") {
    return {
      ...base,
      value: state.navigation.distanceRemainingKm === null ? "—" : state.navigation.distanceRemainingKm.toFixed(1),
      sub: state.navigation.status === "idle" ? "No destination" : state.navigation.status.replaceAll("-", " "),
    };
  }
  if (context === "vehicle") {
    return { ...base, value: state.vehicle.gear.slice(0, 1).toUpperCase(), sub: `${state.vehicle.speedKph} km/h · ${state.vehicle.batteryVoltage.toFixed(1)} V` };
  }
  if (context === "phone" && state.phone.call !== "idle") {
    return { ...base, value: state.phone.call.toUpperCase(), sub: state.phone.contact ?? "Unknown caller" };
  }
  if (context === "cameras" && state.os.camera.status === "failed") {
    return { ...base, value: "OFFLINE", sub: "Recovery required", gauge: { ...base.gauge, color: "warning" } };
  }
  return base;
}
