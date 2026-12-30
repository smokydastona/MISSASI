import { describe, expect, it } from "vitest";
import {
  createInitialSession,
  reduceSession,
  type SessionEvent,
} from "../../src/core/reducer";

const event = (type: SessionEvent["type"], payload: Record<string, unknown> = {}): SessionEvent => ({
  type,
  payload,
});

describe("simulation session reducer", () => {
  it("starts in a truthful cold, disconnected session", () => {
    const session = createInitialSession(123);

    expect(session.lifecycle).toEqual("cold");
    expect(session.gateway.connection).toEqual("disconnected");
    expect(session.evidence.classification).toEqual("simulated");
    expect(session.clock.seed).toBe(123);
  });

  it("transitions ignition through boot to ready", () => {
    let session = createInitialSession(7);
    session = reduceSession(session, event("ignition.on"));
    expect(session.lifecycle).toBe("booting");
    session = reduceSession(session, event("boot.progress", { progress: 100 }));
    expect(session.lifecycle).toBe("ready");
    expect(session.diagnostics.at(-1)?.type).toBe("lifecycle.ready");
  });

  it("propagates reverse gear to the head unit camera without promoting hardware evidence", () => {
    let session = createInitialSession(9);
    session = reduceSession(session, event("ignition.on"));
    session = reduceSession(session, event("boot.progress", { progress: 100 }));
    session = reduceSession(session, event("vehicle.gear", { gear: "reverse" }));

    expect(session.vehicle.gear).toBe("reverse");
    expect(session.os.screen).toBe("camera-rear");
    expect(session.os.camera.label).toContain("Simulated");
    expect(session.evidence.capabilities.live_preview).toBe("blocked");
  });

  it("rejects invalid transitions and preserves the previous state", () => {
    const session = createInitialSession(4);
    const next = reduceSession(session, event("boot.progress", { progress: 40 }));

    expect(next.lifecycle).toBe(session.lifecycle);
    expect(next.diagnostics.at(-1)?.type).toBe("transition.rejected");
  });

  it("uses the same seeded sequence for identical sessions", () => {
    const first = reduceSession(createInitialSession(99), event("scenario.tick"));
    const second = reduceSession(createInitialSession(99), event("scenario.tick"));

    expect(first).toEqual(second);
  });
});
