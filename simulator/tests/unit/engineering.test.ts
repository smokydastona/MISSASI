import { describe, expect, it } from "vitest";
import { createInitialSession, reduceSession } from "../../src/core/reducer";
import { scenarioCatalog, runScenarioStep } from "../../src/scenarios/runner";

describe("engineering laboratory", () => {
  it("injects and recovers deterministic hardware faults", () => {
    let state = reduceSession(createInitialSession(31), { type: "fault.inject", payload: { component: "rear-camera", fault: "stale-frame" } });
    expect(state.hardware.components["rear-camera"].fault).toBe("stale-frame");
    state = reduceSession(state, { type: "fault.recover", payload: { component: "rear-camera" } });
    expect(state.hardware.components["rear-camera"].fault).toBeNull();
  });

  it("provides all required deterministic scenarios with stepwise playback", () => {
    expect(scenarioCatalog).toHaveLength(30);
    const scenario = scenarioCatalog.find((item) => item.id === "reverse-parking");
    expect(scenario?.events.length).toBeGreaterThan(0);
    const result = runScenarioStep(createInitialSession(31), scenario!, 0);
    expect(result.state.diagnostics.length).toBeGreaterThan(0);
    expect(result.nextIndex).toBe(1);
  });
});
