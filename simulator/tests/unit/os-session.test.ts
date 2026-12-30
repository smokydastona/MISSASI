import { describe, expect, it } from "vitest";
import { createInitialSession, reduceSession } from "../../src/core/reducer";

const reduce = (seed: number, events: Array<{ type: never; payload: Record<string, unknown> }>) => events.reduce(reduceSession, createInitialSession(seed));

describe("MISSASI OS session interactions", () => {
  it("plays local media and exposes audio focus state", () => {
    const session = reduce(3, [
      { type: "media.play" as never, payload: {} },
    ]);
    expect(session.media.playing).toBe(true);
    expect(session.media.source).toBe("local");
    expect(session.media.audioFocus).toBe("media");
  });

  it("interrupts media for an incoming simulated call", () => {
    const session = reduce(3, [
      { type: "media.play" as never, payload: {} },
      { type: "phone.incoming" as never, payload: { contact: "Maya" } },
    ]);
    expect(session.phone.call).toBe("ringing");
    expect(session.media.playing).toBe(false);
    expect(session.media.audioFocus).toBe("call");
  });

  it("shows truthful navigation loss and keeps the last route state", () => {
    const session = reduce(5, [
      { type: "navigation.start" as never, payload: { destination: "Demo overlook" } },
      { type: "gps.loss" as never, payload: {} },
    ]);
    expect(session.navigation.destination).toBe("Demo overlook");
    expect(session.navigation.status).toBe("gps-unavailable");
    expect(session.evidence.classification).toBe("simulated");
  });
});
