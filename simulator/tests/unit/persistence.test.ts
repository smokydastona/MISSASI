import { describe, expect, it } from "vitest";
import { decodePreferences, encodePreferences, type SimulatorPreferences } from "../../src/core/persistence";

describe("versioned simulator persistence", () => {
  it("round-trips non-sensitive preferences", () => {
    const preferences: SimulatorPreferences = { version: 1, themeId: "moonlight", mode: "engineering", reducedMotion: true, viewport: { width: 800, height: 480 } };
    expect(decodePreferences(encodePreferences(preferences))).toEqual(preferences);
  });

  it("rejects corrupted and sensitive storage payloads", () => {
    expect(decodePreferences("not-json")).toBeNull();
    expect(decodePreferences(JSON.stringify({ version: 1, accessToken: "secret" }))).toBeNull();
  });
});
