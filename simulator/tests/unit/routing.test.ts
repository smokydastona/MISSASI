import { createInitialSession, reduceSession } from "../../src/core/reducer";
import { describe, expect, test } from "vitest";

describe("route.set", () => {
  test("sets the route from shared state", () => {
    const next = reduceSession(createInitialSession(), { type: "route.set", payload: { route: "media" } });
    expect(next.os.screen).toBe("media");
  });

  test("empty route returns home", () => {
    const next = reduceSession(createInitialSession(), { type: "route.set", payload: { route: "" } });
    expect(next.os.screen).toBe("home");
  });

  test("unknown route is rejected", () => {
    const next = reduceSession(createInitialSession(), { type: "route.set", payload: { route: "nope" } });
    expect(next.os.screen).toBe("home");
  });

  test("reverse blocks navigation to a non-camera route", () => {
    let state = reduceSession(createInitialSession(), { type: "ignition.on" });
    state = reduceSession(state, { type: "boot.progress", payload: { progress: 100 } });
    state = reduceSession(state, { type: "vehicle.gear", payload: { gear: "reverse" } });
    const next = reduceSession(state, { type: "route.set", payload: { route: "media" } });
    expect(next.os.screen).not.toBe("media");
  });

  test("reverse permits camera route", () => {
    let state = reduceSession(createInitialSession(), { type: "ignition.on" });
    state = reduceSession(state, { type: "boot.progress", payload: { progress: 100 } });
    state = reduceSession(state, { type: "vehicle.gear", payload: { gear: "reverse" } });
    const next = reduceSession(state, { type: "route.set", payload: { route: "cameras" } });
    expect(next.os.screen).toBe("cameras");
  });
});
