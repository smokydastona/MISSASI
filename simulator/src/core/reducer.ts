import type { DiagnosticEntry, SessionEvent, SessionState, VehicleGear } from "./types";

export type { SessionEvent } from "./types";

const CAPABILITIES = {
  camera_control: "blocked",
  live_preview: "blocked",
  media_access: "partial",
  vehicle_power_coordination: "partial",
  audio_routing: "partial",
  platform_state_contracts: "complete",
  physical_controls: "blocked",
  power_supervision: "partial",
} as const;

const initialCamera = {
  source: "none" as const,
  status: "failed" as const,
  label: "Simulated camera feed unavailable",
};

export function createInitialSession(seed = 1): SessionState {
  if (!Number.isSafeInteger(seed) || seed < 0) {
    throw new RangeError("simulation seed must be a non-negative safe integer");
  }
  return {
    version: 1,
    lifecycle: "cold",
    bootProgress: 0,
    clock: { seed, tick: 0 },
    gateway: { connection: "disconnected", sequence: 0 },
    vehicle: { ignition: false, gear: "park", speedKph: 0, batteryVoltage: 12.6 },
    os: { screen: "home", camera: initialCamera },
    companion: { screen: "status" },
    evidence: { classification: "simulated", capabilities: CAPABILITIES },
    diagnostics: [],
  };
}

function diagnostic(
  session: SessionState,
  type: string,
  detail: string,
  severity: DiagnosticEntry["severity"] = "info",
): DiagnosticEntry {
  const sequence = session.diagnostics.length + 1;
  return {
    id: `${session.clock.seed}-${sequence}`,
    type,
    severity,
    sequence,
    at: session.clock.tick,
    detail,
  };
}

function withDiagnostic(
  session: SessionState,
  type: string,
  detail: string,
  severity: DiagnosticEntry["severity"] = "info",
): SessionState {
  return { ...session, diagnostics: [...session.diagnostics, diagnostic(session, type, detail, severity)] };
}

function reject(session: SessionState, detail: string): SessionState {
  return withDiagnostic(session, "transition.rejected", detail, "warning");
}

function readProgress(payload: Readonly<Record<string, unknown>>): number | null {
  const value = payload.progress;
  return typeof value === "number" && Number.isFinite(value) && value >= 0 && value <= 100 ? value : null;
}

function readGear(payload: Readonly<Record<string, unknown>>): VehicleGear | null {
  const value = payload.gear;
  return value === "park" || value === "reverse" || value === "neutral" || value === "drive" ? value : null;
}

export function reduceSession(session: SessionState, event: SessionEvent): SessionState {
  const ticked: SessionState = { ...session, clock: { ...session.clock, tick: session.clock.tick + 1 } };

  switch (event.type) {
    case "ignition.on":
      if (ticked.vehicle.ignition || (ticked.lifecycle !== "cold" && ticked.lifecycle !== "sleeping")) {
        return reject(ticked, "ignition.on requires a cold or sleeping session");
      }
      return withDiagnostic(
        { ...ticked, lifecycle: "booting", bootProgress: 0, vehicle: { ...ticked.vehicle, ignition: true } },
        "lifecycle.booting",
        "Ignition started the simulated boot sequence",
      );

    case "ignition.off":
      if (!ticked.vehicle.ignition) return reject(ticked, "ignition.off requires ignition to be on");
      return withDiagnostic(
        { ...ticked, lifecycle: "shutting-down", vehicle: { ...ticked.vehicle, ignition: false } },
        "lifecycle.shutting-down",
        "Simulated shutdown requested",
      );

    case "boot.progress": {
      const progress = readProgress(event.payload);
      if (ticked.lifecycle !== "booting" || progress === null) {
        return reject(ticked, "boot.progress requires booting lifecycle and progress from 0 to 100");
      }
      if (progress < ticked.bootProgress) return reject(ticked, "boot progress cannot move backwards");
      if (progress < 100) {
        return { ...ticked, bootProgress: progress };
      }
      return withDiagnostic({ ...ticked, lifecycle: "ready", bootProgress: 100 }, "lifecycle.ready", "Simulated services are ready");
    }

    case "vehicle.gear": {
      const gear = readGear(event.payload);
      if (gear === null || !ticked.vehicle.ignition || ticked.lifecycle !== "ready") {
        return reject(ticked, "vehicle.gear requires a ready session and valid gear");
      }
      const camera = gear === "reverse"
        ? { source: "rear" as const, status: "available" as const, label: "Simulated rear parking camera" }
        : initialCamera;
      return withDiagnostic(
        { ...ticked, vehicle: { ...ticked.vehicle, gear }, os: { ...ticked.os, screen: gear === "reverse" ? "camera-rear" : "home", camera } },
        gear === "reverse" ? "camera.reverse-active" : "camera.reverse-exited",
        gear === "reverse" ? "Reverse gear selected the simulated rear camera" : "Reverse gear exited",
      );
    }

    case "gateway.connect":
      return withDiagnostic({ ...ticked, gateway: { connection: "connected", sequence: ticked.gateway.sequence + 1 } }, "gateway.connected", "Simulated gateway connected");

    case "gateway.disconnect":
      return withDiagnostic({ ...ticked, gateway: { connection: "disconnected", sequence: ticked.gateway.sequence + 1 } }, "gateway.disconnected", "Simulated gateway disconnected", "warning");

    case "camera.failure":
      return withDiagnostic(
        { ...ticked, os: { ...ticked.os, camera: { ...ticked.os.camera, status: "failed", label: "Simulated camera failure" } } },
        "camera.failed",
        "Simulated camera failure injected",
        "error",
      );

    case "camera.recover":
      return withDiagnostic(
        { ...ticked, os: { ...ticked.os, camera: { ...ticked.os.camera, status: "available", label: "Simulated camera feed recovered" } } },
        "camera.recovered",
        "Simulated camera recovered",
      );

    case "scenario.tick":
      return withDiagnostic(ticked, "scenario.tick", "Deterministic simulation tick advanced");
  }
}
