import type { DiagnosticEntry, SessionEvent, SessionState, VehicleGear, RepeatMode, CameraPosition } from "./types";
import { createDefaultRotaryConfiguration, getRotaryProfile, redistributeAssignments, type RotaryBoard, type RotaryRole } from "./rotary";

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
  trackId: null as string | null,
  guidelinesEnabled: false,
  fullscreenEnabled: false,
  bufferingStatus: "idle" as const,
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
    companion: { screen: "status", pairing: "unpaired", assistantDraft: "" },
    media: { playing: false, source: "local", track: 0, trackId: null, audioFocus: "none", shuffleEnabled: false, repeatMode: "off", volume: 35, bufferingStatus: "idle" },
    phone: { call: "idle", contact: null },
    navigation: { status: "idle", destination: null, distanceRemainingKm: null },
    controls: { volume: 35, lastInput: null },
    rotary: { configuration: createDefaultRotaryConfiguration(), activeSlotId: "primary" },
    hardware: { components: {
      "raspberry-pi": { available: true, connected: true, fault: null, evidence: "simulated; not hardware verified" },
      "rear-camera": { available: true, connected: true, fault: null, evidence: "camera_control blocked at E0" },
      "front-camera": { available: true, connected: true, fault: null, evidence: "live_preview blocked at E0" },
      "am-fm-tuner": { available: true, connected: true, fault: null, evidence: "physical tuner not verified" },
      "70mai-a810-lite": { available: false, connected: false, fault: null, evidence: "transport and pairing evidence missing" },
      "can-interface": { available: true, connected: true, fault: null, evidence: "vehicle mapping and bench evidence missing" },
      "gnss": { available: true, connected: true, fault: null, evidence: "simulated GNSS only" },
      "bluetooth": { available: true, connected: true, fault: null, evidence: "simulated Bluetooth only" },
      "wifi": { available: true, connected: true, fault: null, evidence: "simulated Wi-Fi only" },
      "watchdog": { available: true, connected: true, fault: null, evidence: "simulated watchdog only" },
      "display": { available: true, connected: true, fault: null, evidence: "physical display not verified" },
    } },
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

function readProgress(payload: Readonly<Record<string, unknown>> | undefined): number | null {
  const value = payload?.progress;
  return typeof value === "number" && Number.isFinite(value) && value >= 0 && value <= 100 ? value : null;
}

function readGear(payload: Readonly<Record<string, unknown>> | undefined): VehicleGear | null {
  const value = payload?.gear;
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
        ? { ...initialCamera, source: "rear" as const, status: "available" as const, label: "Simulated rear parking camera" }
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

    case "gateway.expire":
      return withDiagnostic({ ...ticked, gateway: { connection: "expired", sequence: ticked.gateway.sequence + 1 } }, "gateway.expired", "Simulated gateway session expired", "warning");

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

    case "media.play": {
      const source = event.payload?.source;
      const nextSource = source === "local" || source === "usb" || source === "radio" || source === "bluetooth" ? source : ticked.media.source;
      return withDiagnostic({ ...ticked, media: { ...ticked.media, source: nextSource, playing: true, audioFocus: "media" } }, "media.playing", `${nextSource} demonstration media started`);
    }

    case "media.pause":
      return withDiagnostic({ ...ticked, media: { ...ticked.media, playing: false, audioFocus: "none" } }, "media.paused", "Local demonstration media paused");

    case "media.next":
      return withDiagnostic({ ...ticked, media: { ...ticked.media, track: ticked.media.track + 1, playing: true, audioFocus: "media" } }, "media.next", "Advanced to the next synthetic track");

    case "media.previous":
      return withDiagnostic({ ...ticked, media: { ...ticked.media, track: Math.max(0, ticked.media.track - 1), playing: true, audioFocus: "media" } }, "media.previous", "Returned to the previous synthetic track");

    case "media.select": {
      const trackId = typeof event.payload?.trackId === "string" ? event.payload.trackId : null;
      const track = typeof event.payload?.track === "number" && Number.isInteger(event.payload.track) ? event.payload.track : ticked.media.track;
      return withDiagnostic(
        { ...ticked, media: { ...ticked.media, track, trackId, playing: false, audioFocus: "media", bufferingStatus: "idle" } },
        "media.selected",
        `Selected remote media track ${trackId ?? ticked.media.track}`,
      );
    }

    case "media.seek": {
      const currentTime = typeof event.payload?.currentTime === "number" && Number.isFinite(event.payload.currentTime) ? event.payload.currentTime : null;
      return withDiagnostic({ ...ticked, media: { ...ticked.media } }, "media.seeked", currentTime === null ? "Seek requested" : `Seeked to ${currentTime}s`);
    }

    case "media.shuffle":
      return withDiagnostic({ ...ticked, media: { ...ticked.media, shuffleEnabled: !ticked.media.shuffleEnabled } }, "media.shuffle", `Shuffle ${ticked.media.shuffleEnabled ? "disabled" : "enabled"}`);

    case "media.repeat": {
      const nextMode: RepeatMode = ticked.media.repeatMode === "off" ? "track" : ticked.media.repeatMode === "track" ? "playlist" : "off";
      return withDiagnostic({ ...ticked, media: { ...ticked.media, repeatMode: nextMode } }, "media.repeat", `Repeat mode: ${nextMode}`);
    }

    case "media.volume": {
      const delta = typeof event.payload?.delta === "number" ? event.payload.delta : 0;
      const absolute = typeof event.payload?.value === "number" ? event.payload.value : null;
      const next = absolute === null ? Math.max(0, Math.min(100, ticked.media.volume + delta)) : Math.max(0, Math.min(100, absolute));
      return withDiagnostic({ ...ticked, media: { ...ticked.media, volume: next } }, "media.volume", `Volume ${next}%`);
    }

    case "media.buffering":
      return withDiagnostic({ ...ticked, media: { ...ticked.media, bufferingStatus: "buffering" } }, "media.buffering", "Remote media buffering");

    case "media.error": {
      const message = typeof event.payload?.message === "string" ? event.payload.message : "Remote media error";
      return withDiagnostic({ ...ticked, media: { ...ticked.media, bufferingStatus: "error", playing: false } }, "media.error", message, "error");
    }

    case "media.ended":
      return withDiagnostic({ ...ticked, media: { ...ticked.media, playing: false, bufferingStatus: "completed" } }, "media.ended", "Remote media playback ended");

    case "camera.select": {
      const trackId = typeof event.payload?.trackId === "string" ? event.payload.trackId : null;
      const source: CameraPosition = typeof event.payload?.source === "string" && (event.payload.source === "front" || event.payload.source === "rear" || event.payload.source === "none") ? event.payload.source : ticked.os.camera.source;
      return withDiagnostic(
        { ...ticked, os: { ...ticked.os, camera: { ...ticked.os.camera, source, trackId, status: "available", bufferingStatus: "idle" } } },
        "camera.selected",
        `Camera selected: ${source}`,
      );
    }

    case "camera.guidelines":
      return withDiagnostic({ ...ticked, os: { ...ticked.os, camera: { ...ticked.os.camera, guidelinesEnabled: !ticked.os.camera.guidelinesEnabled } } }, "camera.guidelines", `Parking guidelines ${ticked.os.camera.guidelinesEnabled ? "disabled" : "enabled"}`);

    case "camera.fullscreen":
      return withDiagnostic({ ...ticked, os: { ...ticked.os, camera: { ...ticked.os.camera, fullscreenEnabled: !ticked.os.camera.fullscreenEnabled } } }, "camera.fullscreen", `Fullscreen ${ticked.os.camera.fullscreenEnabled ? "exited" : "entered"}`);

    case "camera.buffering":
      return withDiagnostic({ ...ticked, os: { ...ticked.os, camera: { ...ticked.os.camera, bufferingStatus: "buffering" } } }, "camera.buffering", "Remote camera buffering");

    case "camera.error": {
      const message = typeof event.payload?.message === "string" ? event.payload.message : "Remote camera error";
      return withDiagnostic(
        { ...ticked, os: { ...ticked.os, camera: { ...ticked.os.camera, status: "failed", bufferingStatus: "error", label: message } } },
        "camera.error",
        message,
        "error",
      );
    }

    case "camera.ended":
      return withDiagnostic({ ...ticked, os: { ...ticked.os, camera: { ...ticked.os.camera, bufferingStatus: "completed" } } }, "camera.ended", "Remote camera playback ended");

    case "phone.incoming": {
      const contact = typeof event.payload?.contact === "string" && event.payload.contact.trim() ? event.payload.contact.trim() : "Synthetic contact";
      return withDiagnostic({ ...ticked, phone: { call: "ringing", contact }, media: { ...ticked.media, playing: false, audioFocus: "call" } }, "phone.incoming", `Incoming simulated call from ${contact}`);
    }

    case "phone.accept":
      if (ticked.phone.call !== "ringing") return reject(ticked, "phone.accept requires a ringing simulated call");
      return withDiagnostic({ ...ticked, phone: { ...ticked.phone, call: "active" } }, "phone.active", "Simulated call accepted");

    case "phone.end":
      return withDiagnostic({ ...ticked, phone: { call: "ended", contact: null }, media: { ...ticked.media, audioFocus: "none" } }, "phone.ended", "Simulated call ended");

    case "navigation.start": {
      const destination = typeof event.payload?.destination === "string" && event.payload.destination.trim() ? event.payload.destination.trim() : "Demo destination";
      return withDiagnostic({ ...ticked, navigation: { status: "navigating", destination, distanceRemainingKm: 12.4 }, os: { ...ticked.os, screen: "navigation", camera: initialCamera } }, "navigation.started", `Synthetic route started to ${destination}`);
    }

    case "navigation.cancel":
      return withDiagnostic({ ...ticked, navigation: { status: "idle", destination: null, distanceRemainingKm: null } }, "navigation.cancelled", "Synthetic route cancelled");

    case "gps.loss":
      return withDiagnostic({ ...ticked, navigation: { ...ticked.navigation, status: "gps-unavailable" } }, "navigation.gps-lost", "Synthetic GPS signal lost; route state retained", "warning");

    case "gps.recover":
      return withDiagnostic({ ...ticked, navigation: { ...ticked.navigation, status: ticked.navigation.destination ? "navigating" : "idle" } }, "navigation.gps-recovered", "Synthetic GPS signal recovered");

    case "pairing.begin":
      return withDiagnostic({ ...ticked, companion: { ...ticked.companion, pairing: "waiting-approval" } }, "pairing.waiting-approval", "Synthetic pairing invitation is waiting for administrator approval");

    case "pairing.approve":
      if (ticked.companion.pairing !== "waiting-approval") return reject(ticked, "pairing.approve requires a pending synthetic invitation");
      return withDiagnostic({ ...ticked, companion: { ...ticked.companion, pairing: "paired" }, gateway: { connection: "connected", sequence: ticked.gateway.sequence + 1 } }, "pairing.approved", "Synthetic companion pairing approved");

    case "pairing.reject":
      if (ticked.companion.pairing !== "waiting-approval") return reject(ticked, "pairing.reject requires a pending synthetic invitation");
      return withDiagnostic({ ...ticked, companion: { ...ticked.companion, pairing: "rejected" } }, "pairing.rejected", "Synthetic companion pairing rejected", "warning");

    case "control.rotate": {
      const control = typeof event.payload?.control === "string" ? event.payload.control : "unknown";
      const delta = typeof event.payload?.delta === "number" && Number.isFinite(event.payload.delta) ? Math.trunc(event.payload.delta) : 0;
      if (control !== "volume_encoder" && control !== "menu_encoder") return reject(ticked, "unsupported virtual control");
      return withDiagnostic({ ...ticked, controls: { volume: control === "volume_encoder" ? Math.max(0, Math.min(100, ticked.controls.volume + delta)) : ticked.controls.volume, lastInput: control } }, "control.rotate", `${control} rotated by ${delta}`);
    }

    case "control.press": {
      const control = typeof event.payload?.control === "string" ? event.payload.control : "unknown";
      if (!["volume_encoder", "menu_encoder", "home", "back", "mute", "steering_wheel"].includes(control)) return reject(ticked, "unsupported virtual control");
      return withDiagnostic({ ...ticked, controls: { ...ticked.controls, lastInput: control }, os: { ...ticked.os, screen: control === "home" ? "home" : ticked.os.screen } }, "control.press", `${control} pressed`);
    }

    case "fault.inject": {
      const component = typeof event.payload?.component === "string" ? event.payload.component : "unknown";
      const fault = typeof event.payload?.fault === "string" ? event.payload.fault : "unavailable";
      const current = ticked.hardware.components[component];
      if (!current) return reject(ticked, `unknown hardware component: ${component}`);
      const components = { ...ticked.hardware.components, [component]: { ...current, connected: false, fault } };
      return withDiagnostic({ ...ticked, hardware: { components }, os: component === "rear-camera" ? { ...ticked.os, camera: { ...ticked.os.camera, status: "failed", label: `Simulated ${fault} on ${component}` } } : ticked.os }, "fault.injected", `${component}: ${fault}`, "error");
    }

    case "fault.recover": {
      const component = typeof event.payload?.component === "string" ? event.payload.component : "unknown";
      const current = ticked.hardware.components[component];
      if (!current) return reject(ticked, `unknown hardware component: ${component}`);
      const components = { ...ticked.hardware.components, [component]: { ...current, connected: true, fault: null } };
      return withDiagnostic({ ...ticked, hardware: { components }, os: component === "rear-camera" ? { ...ticked.os, camera: { ...ticked.os.camera, status: "available", label: "Simulated camera feed recovered" } } : ticked.os }, "fault.recovered", `${component} recovered`);
    }

    case "rotary.configure": {
      const mode = event.payload?.mode === "dual" ? "dual" : "single";
      const primaryBoard = event.payload?.primaryBoard === "waveshare-1.8" || event.payload?.primaryBoard === "generic-esp32" ? event.payload.primaryBoard : "crowpanel-1.28";
      const secondaryBoard = event.payload?.secondaryBoard === "crowpanel-1.28" || event.payload?.secondaryBoard === "generic-esp32" ? event.payload.secondaryBoard : "waveshare-1.8";
      const primaryProfile = getRotaryProfile(primaryBoard as RotaryBoard);
      const base = createDefaultRotaryConfiguration();
      const slots = [{ ...base.slots[0], board: primaryProfile.board, resolution: primaryProfile.resolution }];
      if (mode === "dual") {
        const secondaryProfile = getRotaryProfile(secondaryBoard as RotaryBoard);
        slots.push({ id: "secondary", board: secondaryProfile.board, placement: "right", connected: true, resolution: secondaryProfile.resolution });
      }
      const configuration = redistributeAssignments({ ...base, mode, slots, assignments: { ...base.assignments, ...(mode === "dual" ? { media: "secondary", automatic: "secondary" } : {}) } });
      return withDiagnostic({ ...ticked, rotary: { configuration, activeSlotId: "primary" } }, "rotary.configured", `${mode} rotary configuration selected`);
    }

    case "rotary.assign": {
      const role = event.payload?.role;
      const slotId = event.payload?.slotId;
      if (typeof role !== "string" || typeof slotId !== "string") return reject(ticked, "invalid rotary assignment");
      const configuration = redistributeAssignments({ ...ticked.rotary.configuration, assignments: { ...ticked.rotary.configuration.assignments, [role as RotaryRole]: slotId } });
      return withDiagnostic({ ...ticked, rotary: { ...ticked.rotary, configuration, activeSlotId: ticked.rotary.activeSlotId ?? slotId } }, "rotary.assigned", `${role} assigned to ${slotId}`);
    }

    case "rotary.connection": {
      const slotId = typeof event.payload?.slotId === "string" ? event.payload.slotId : "";
      const connected = event.payload?.connected !== false;
      const slots = ticked.rotary.configuration.slots.map((slot) => slot.id === slotId ? { ...slot, connected } : slot);
      const configuration = redistributeAssignments({ ...ticked.rotary.configuration, slots });
      const activeSlotId = slots.find((slot) => slot.id === ticked.rotary.activeSlotId && slot.connected)?.id ?? slots.find((slot) => slot.connected)?.id ?? null;
      return withDiagnostic({ ...ticked, rotary: { configuration, activeSlotId } }, connected ? "rotary.connected" : "rotary.disconnected", `${slotId} ${connected ? "connected" : "disconnected"}`);
    }

    case "route.set": {
      const route = typeof event.payload?.route === "string" ? event.payload.route : "";
      const valid = route === "" || route === "home" || route === "navigation" || route === "media" || route === "radio" || route === "phone" || route === "cameras" || route === "vehicle" || route === "trails" || route === "aircraft" || route === "ships" || route === "weather" || route === "climate" || route === "energy" || route === "water" || route === "level" || route === "track" || route === "lights" || route === "ambient" || route === "pictures" || route === "videos" || route === "settings";
      if (!valid) return reject(ticked, `unknown route: ${route}`);
      if (ticked.vehicle.gear === "reverse" && route !== "cameras" && route !== "home") {
        return withDiagnostic(ticked, "route.reversed-restriction", `Route ${route} blocked while reversing`);
      }
      return withDiagnostic({ ...ticked, os: { ...ticked.os, screen: route === "" ? "home" : route } }, "route.changed", `Route set to ${route || "home"}`);
    }

    case "companion.screen": {
      const screen = event.payload?.screen;
      const valid = screen === "status" || screen === "health" || screen === "assistant" || screen === "diagnostics" || screen === "recovery" || screen === "more";
      if (!valid) return reject(ticked, "unknown companion screen");
      return withDiagnostic({ ...ticked, companion: { ...ticked.companion, screen } }, "companion.screen", `Remote screen: ${screen}`);
    }

    case "scenario.tick":
      return withDiagnostic(ticked, "scenario.tick", "Deterministic simulation tick advanced");

    default:
      return ticked;
  }
}
