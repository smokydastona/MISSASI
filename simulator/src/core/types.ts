import type { RotaryConfiguration } from "./rotary";

export type Lifecycle =
  | "cold"
  | "booting"
  | "ready"
  | "standby"
  | "sleeping"
  | "shutting-down"
  | "safe-mode"
  | "failed";

export type GatewayConnection = "disconnected" | "connecting" | "connected" | "expired" | "revoked";
export type VehicleGear = "park" | "reverse" | "neutral" | "drive";
export type CapabilityStatus = "complete" | "partial" | "blocked" | "unsupported";
export type RepeatMode = "off" | "track" | "playlist";
export type CameraPosition = "front" | "rear" | "none";

export interface DiagnosticEntry {
  readonly id: string;
  readonly type: string;
  readonly severity: "info" | "warning" | "error";
  readonly sequence: number;
  readonly at: number;
  readonly detail: string;
}

export interface SessionEvent {
  readonly type:
    | "ignition.on"
    | "ignition.off"
    | "boot.progress"
    | "vehicle.gear"
    | "gateway.connect"
    | "gateway.disconnect"
    | "gateway.expire"
    | "camera.failure"
    | "camera.recover"
    | "camera.select"
    | "camera.guidelines"
    | "camera.fullscreen"
    | "camera.buffering"
    | "camera.canplay"
    | "camera.error"
    | "camera.ended"
    | "media.play"
    | "media.pause"
    | "media.next"
    | "media.previous"
    | "media.select"
    | "media.seek"
    | "media.shuffle"
    | "media.repeat"
    | "media.volume"
    | "media.buffering"
    | "media.canplay"
    | "media.error"
    | "media.ended"
    | "phone.incoming"
    | "phone.accept"
    | "phone.end"
    | "navigation.start"
    | "navigation.cancel"
    | "gps.loss"
    | "gps.recover"
    | "pairing.begin"
    | "pairing.approve"
    | "pairing.reject"
    | "control.rotate"
    | "control.press"
    | "fault.inject"
    | "fault.recover"
    | "rotary.configure"
    | "rotary.assign"
    | "rotary.connection"
    | "route.set"
    | "companion.screen"
    | "scenario.tick";
  readonly payload?: Readonly<Record<string, unknown>>;
}

export interface SessionState {
  readonly version: 1;
  readonly lifecycle: Lifecycle;
  readonly bootProgress: number;
  readonly clock: {
    readonly seed: number;
    readonly tick: number;
  };
  readonly gateway: {
    readonly connection: GatewayConnection;
    readonly sequence: number;
  };
  readonly vehicle: {
    readonly ignition: boolean;
    readonly gear: VehicleGear;
    readonly speedKph: number;
    readonly batteryVoltage: number;
  };
  readonly os: {
    readonly screen: string;
    readonly camera: {
      readonly source: CameraPosition;
      readonly status: "available" | "stale" | "failed";
      readonly label: string;
      readonly trackId: string | null;
      readonly guidelinesEnabled: boolean;
      readonly fullscreenEnabled: boolean;
      readonly bufferingStatus: "idle" | "buffering" | "stalled" | "error" | "completed";
    };
  };
  readonly companion: {
    readonly screen: "status" | "health" | "assistant" | "diagnostics" | "recovery" | "more";
    readonly pairing: "unpaired" | "waiting-approval" | "paired" | "rejected";
    readonly assistantDraft: string;
  };
  readonly media: {
    readonly playing: boolean;
    readonly source: "local" | "usb" | "radio" | "bluetooth";
    readonly track: number;
    readonly trackId: string | null;
    readonly audioFocus: "none" | "media" | "navigation" | "call";
    readonly shuffleEnabled: boolean;
    readonly repeatMode: RepeatMode;
    readonly volume: number;
    readonly bufferingStatus: "idle" | "buffering" | "stalled" | "error" | "completed";
  };
  readonly phone: {
    readonly call: "idle" | "ringing" | "active" | "ended";
    readonly contact: string | null;
  };
  readonly navigation: {
    readonly status: "idle" | "routing" | "navigating" | "gps-unavailable" | "arrived";
    readonly destination: string | null;
    readonly distanceRemainingKm: number | null;
  };
  readonly controls: {
    readonly volume: number;
    readonly lastInput: string | null;
  };
  readonly rotary: {
    readonly configuration: RotaryConfiguration;
    readonly activeSlotId: string | null;
  };
  readonly hardware: {
    readonly components: Readonly<Record<string, { readonly available: boolean; readonly connected: boolean; readonly fault: string | null; readonly evidence: string }>>;
  };
  readonly evidence: {
    readonly classification: "simulated";
    readonly capabilities: Readonly<Record<string, CapabilityStatus>>;
  };
  readonly diagnostics: readonly DiagnosticEntry[];
}
