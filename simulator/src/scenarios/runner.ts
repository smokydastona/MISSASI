import { reduceSession } from "../core/reducer";
import type { SessionEvent, SessionState } from "../core/types";

export interface ScenarioDefinition {
  readonly id: string;
  readonly title: string;
  readonly events: readonly SessionEvent[];
  readonly completion: string;
  readonly expected?: (state: SessionState) => boolean;
}

const event = (type: SessionEvent["type"], payload: Record<string, unknown> = {}): SessionEvent => ({ type, payload });

const scenarioSpecs: readonly [string, string, SessionEvent[]][] = [
  ["first-time-setup", "First-time setup", [event("gateway.connect"), event("pairing.begin"), event("pairing.approve")]],
  ["cold-boot", "Cold boot", [event("ignition.on"), event("boot.progress", { progress: 100 })]],
  ["quick-ignition-cycle", "Quick ignition cycle", [event("ignition.on"), event("boot.progress", { progress: 100 }), event("ignition.off")]],
  ["normal-driving", "Normal driving", [event("ignition.on"), event("boot.progress", { progress: 100 }), event("vehicle.gear", { gear: "drive" })]],
  ["day-to-night", "Day-to-night transition", [event("scenario.tick")]],
  ["reverse-parking", "Reverse parking", [event("ignition.on"), event("boot.progress", { progress: 100 }), event("vehicle.gear", { gear: "reverse" })]],
  ["rear-camera-failure", "Rear-camera failure", [event("fault.inject", { component: "rear-camera", fault: "disconnect" })]],
  ["camera-recovery", "Camera recovery", [event("fault.inject", { component: "rear-camera", fault: "disconnect" }), event("fault.recover", { component: "rear-camera" })]],
  ["dashcam-disconnected", "Dashcam disconnected", [event("fault.inject", { component: "70mai-a810-lite", fault: "disconnected" })]],
  ["navigation-rerouting", "Navigation rerouting", [event("navigation.start", { destination: "Demo overlook" }), event("scenario.tick")]],
  ["gps-unavailable", "GPS unavailable", [event("navigation.start", { destination: "Demo overlook" }), event("gps.loss")]],
  ["radio-signal-loss", "Radio signal loss", [event("fault.inject", { component: "am-fm-tuner", fault: "signal-loss" })]],
  ["bluetooth-audio-interruption", "Bluetooth audio interruption", [event("media.play"), event("fault.inject", { component: "bluetooth", fault: "disconnected" })]],
  ["incoming-phone-call", "Incoming phone call", [event("media.play"), event("phone.incoming", { contact: "Maya" })]],
  ["companion-pairing", "Companion pairing", [event("pairing.begin"), event("pairing.approve")]],
  ["pairing-rejection", "Pairing rejection", [event("pairing.begin"), event("pairing.reject")]],
  ["companion-connection-loss", "Companion connection loss", [event("gateway.connect"), event("gateway.disconnect")]],
  ["gateway-session-expiry", "Gateway session expiry", [event("gateway.connect"), event("gateway.expire")]],
  ["vehicle-communication-failure", "Vehicle communication failure", [event("fault.inject", { component: "can-interface", fault: "timeout" })]],
  ["low-battery", "Low battery", [event("fault.inject", { component: "raspberry-pi", fault: "brownout-risk" })]],
  ["overtemperature", "Overtemperature", [event("fault.inject", { component: "raspberry-pi", fault: "temperature-high" })]],
  ["watchdog-recovery", "Watchdog recovery", [event("fault.inject", { component: "watchdog", fault: "triggered" }), event("fault.recover", { component: "watchdog" })]],
  ["controlled-shutdown", "Controlled shutdown", [event("ignition.on"), event("boot.progress", { progress: 100 }), event("ignition.off")]],
  ["unexpected-power-loss", "Unexpected simulated power loss", [event("fault.inject", { component: "raspberry-pi", fault: "power-interruption" })]],
  ["storage-full", "Storage full", [event("fault.inject", { component: "raspberry-pi", fault: "storage-full" })]],
  ["software-service-failure", "Software service failure", [event("fault.inject", { component: "raspberry-pi", fault: "service-crash" })]],
  ["safe-mode-recovery", "Safe-mode recovery", [event("fault.inject", { component: "raspberry-pi", fault: "service-initialization-failure" }), event("fault.recover", { component: "raspberry-pi" })]],
  ["theme-validation-failure", "Theme validation failure", [event("scenario.tick")]],
  ["animation-resource-failure", "Animation resource failure", [event("fault.inject", { component: "display", fault: "resource-decode-failure" })]],
  ["reduced-motion", "Reduced-motion mode", [event("scenario.tick")]],
];

const expectedByScenario: Readonly<Record<string, (state: SessionState) => boolean>> = {
  "first-time-setup": (state) => state.companion.pairing === "paired" && state.gateway.connection === "connected",
  "cold-boot": (state) => state.lifecycle === "ready",
  "normal-driving": (state) => state.vehicle.gear === "drive",
  "reverse-parking": (state) => state.vehicle.gear === "reverse" && state.os.screen === "camera-rear",
  "camera-recovery": (state) => state.os.camera.status === "available",
  "navigation-rerouting": (state) => state.navigation.destination === "Demo overlook",
  "pairing-rejection": (state) => state.companion.pairing === "rejected",
};

export const scenarioCatalog: readonly ScenarioDefinition[] = scenarioSpecs.map(([id, title, events]) => ({
  id,
  title,
  events,
  completion: expectedByScenario[id] ? "Expected state assertion passed" : "All ordered events applied without an unhandled transition",
  expected: expectedByScenario[id],
}));

export type ScenarioStepOutcome = "applied" | "rejected" | "completed";

export interface ScenarioStepResult {
  readonly state: SessionState;
  readonly nextIndex: number;
  readonly complete: boolean;
  readonly outcome: ScenarioStepOutcome;
}

export function runScenarioStep(session: SessionState, scenario: ScenarioDefinition, index: number): ScenarioStepResult {
  if (!Number.isInteger(index) || index < 0 || index > scenario.events.length) throw new RangeError("scenario step is outside the scenario");
  if (index === scenario.events.length) return { state: session, nextIndex: index, complete: true, outcome: "completed" };
  const state = reduceSession(session, scenario.events[index]);
  const transitionRejected = state.diagnostics.at(-1)?.type === "transition.rejected";
  const assertionFailed = !transitionRejected && index + 1 === scenario.events.length && scenario.expected !== undefined && !scenario.expected(state);
  const rejected = transitionRejected || assertionFailed;
  const nextIndex = rejected ? index : index + 1;
  return { state, nextIndex, complete: nextIndex === scenario.events.length, outcome: rejected ? "rejected" : "applied" };
}
