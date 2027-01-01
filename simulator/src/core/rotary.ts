export type RotaryMode = "single" | "dual";
export type RotaryBoard = "crowpanel-1.28" | "waveshare-1.8" | "generic-esp32";
export type RotaryPlacement = "left" | "right" | "custom";
export type RotaryRole =
  | "media"
  | "radio"
  | "navigation"
  | "climate"
  | "phone"
  | "cameras"
  | "vehicle"
  | "launcher"
  | "automatic";

export interface RotaryProfile {
  readonly board: RotaryBoard;
  readonly name: string;
  readonly resolution: { readonly width: number; readonly height: number };
  readonly led: boolean;
  readonly haptic: boolean;
  readonly touch: boolean;
  readonly evidence: "simulated";
}

export interface RotarySlot {
  readonly id: string;
  readonly board: RotaryBoard;
  readonly placement: RotaryPlacement;
  readonly connected: boolean;
  readonly resolution: { readonly width: number; readonly height: number };
}

export interface RotaryConfiguration {
  readonly mode: RotaryMode;
  readonly slots: readonly RotarySlot[];
  readonly assignments: Readonly<Partial<Record<RotaryRole, string>>>;
}

const PROFILES: Readonly<Record<RotaryBoard, RotaryProfile>> = {
  "crowpanel-1.28": {
    board: "crowpanel-1.28",
    name: "ELECROW CrowPanel 1.28-inch",
    resolution: { width: 240, height: 240 },
    led: true,
    haptic: false,
    touch: false,
    evidence: "simulated",
  },
  "waveshare-1.8": {
    board: "waveshare-1.8",
    name: "Waveshare ESP32-S3-Knob-Touch-LCD-1.8",
    resolution: { width: 360, height: 360 },
    led: false,
    haptic: true,
    touch: true,
    evidence: "simulated",
  },
  "generic-esp32": {
    board: "generic-esp32",
    name: "Generic ESP32 rotary display",
    resolution: { width: 240, height: 240 },
    led: false,
    haptic: false,
    touch: false,
    evidence: "simulated",
  },
};

export function getRotaryProfile(board: RotaryBoard): RotaryProfile {
  return PROFILES[board];
}

export function createDefaultRotaryConfiguration(): RotaryConfiguration {
  const profile = getRotaryProfile("crowpanel-1.28");
  return {
    mode: "single",
    slots: [{
      id: "primary",
      board: profile.board,
      placement: "left",
      connected: true,
      resolution: profile.resolution,
    }],
    assignments: {
      media: "primary",
      launcher: "primary",
      automatic: "primary",
    },
  };
}

export function getRotaryRoles(configuration: RotaryConfiguration): RotaryRole[] {
  return Object.keys(configuration.assignments) as RotaryRole[];
}

function firstConnectedSlot(configuration: RotaryConfiguration): RotarySlot | undefined {
  return configuration.slots.find((slot) => slot.connected);
}

export function redistributeAssignments(configuration: RotaryConfiguration): RotaryConfiguration {
  const fallback = firstConnectedSlot(configuration);
  if (!fallback) return configuration;

  const connected = new Set(configuration.slots.filter((slot) => slot.connected).map((slot) => slot.id));
  const assignments = Object.fromEntries(
    Object.entries(configuration.assignments).map(([role, slotId]) => [role, slotId && connected.has(slotId) ? slotId : fallback.id]),
  ) as Partial<Record<RotaryRole, string>>;

  return { ...configuration, assignments };
}
