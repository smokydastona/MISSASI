import { describe, expect, it } from "vitest";
import { createInitialSession, reduceSession } from "../../src/core/reducer";

describe("virtual automotive controls", () => {
  it("normalizes encoder rotation and clamps volume", () => {
    let state = createInitialSession(21);
    state = reduceSession(state, { type: "control.rotate", payload: { control: "volume_encoder", delta: 12 } });
    state = reduceSession(state, { type: "control.rotate", payload: { control: "volume_encoder", delta: -200 } });
    expect(state.controls.volume).toBe(0);
    expect(state.controls.lastInput).toBe("volume_encoder");
  });

  it("maps menu press to the current head-unit screen", () => {
    const state = reduceSession(createInitialSession(22), { type: "control.press", payload: { control: "home" } });
    expect(state.os.screen).toBe("home");
    expect(state.controls.lastInput).toBe("home");
  });
});
