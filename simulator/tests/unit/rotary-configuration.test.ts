import { describe, expect, it } from "vitest";
import { createInitialSession, reduceSession } from "../../src/core/reducer";

describe("rotary simulator configuration", () => {
  it("starts with one primary display", () => {
    const state = createInitialSession(10);
    expect(state.rotary.configuration.mode).toBe("single");
    expect(state.rotary.configuration.slots).toHaveLength(1);
    expect(state.rotary.activeSlotId).toBe("primary");
  });

  it("enables a dual mixed-board configuration", () => {
    const state = reduceSession(createInitialSession(11), {
      type: "rotary.configure",
      payload: { mode: "dual", primaryBoard: "crowpanel-1.28", secondaryBoard: "waveshare-1.8" },
    });
    expect(state.rotary.configuration.mode).toBe("dual");
    expect(state.rotary.configuration.slots.map((slot) => slot.board)).toEqual(["crowpanel-1.28", "waveshare-1.8"]);
  });

  it("redistributes the secondary assignment when a device disconnects", () => {
    let state = reduceSession(createInitialSession(12), { type: "rotary.configure", payload: { mode: "dual" } });
    state = reduceSession(state, { type: "rotary.assign", payload: { role: "media", slotId: "secondary" } });
    state = reduceSession(state, { type: "rotary.connection", payload: { slotId: "secondary", connected: false } });
    expect(state.rotary.configuration.assignments.media).toBe("primary");
    expect(state.rotary.activeSlotId).toBe("primary");
  });
});
