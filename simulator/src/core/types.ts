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
    | "camera.failure"
    | "camera.recover"
    | "scenario.tick";
  readonly payload: Readonly<Record<string, unknown>>;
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
      readonly source: "rear" | "front" | "none";
      readonly status: "available" | "stale" | "failed";
      readonly label: string;
    };
  };
  readonly companion: {
    readonly screen: "status" | "health" | "assistant" | "diagnostics" | "recovery" | "more";
  };
  readonly evidence: {
    readonly classification: "simulated";
    readonly capabilities: Readonly<Record<string, CapabilityStatus>>;
  };
  readonly diagnostics: readonly DiagnosticEntry[];
}
