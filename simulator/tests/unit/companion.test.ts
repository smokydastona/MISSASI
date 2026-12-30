import { describe, expect, it } from "vitest";
import { createInitialSession, reduceSession } from "../../src/core/reducer";

describe("MISSASI Remote pairing lifecycle", () => {
  it("moves from unpaired through approval to connected", () => {
    let state = reduceSession(createInitialSession(11), { type: "pairing.begin", payload: {} });
    expect(state.companion.pairing).toBe("waiting-approval");
    state = reduceSession(state, { type: "pairing.approve", payload: {} });
    expect(state.companion.pairing).toBe("paired");
    expect(state.gateway.connection).toBe("connected");
  });

  it("keeps a rejection explicit and does not connect", () => {
    let state = reduceSession(createInitialSession(11), { type: "pairing.begin", payload: {} });
    state = reduceSession(state, { type: "pairing.reject", payload: {} });
    expect(state.companion.pairing).toBe("rejected");
    expect(state.gateway.connection).toBe("disconnected");
  });
});
