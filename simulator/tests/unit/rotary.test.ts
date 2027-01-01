import { describe, expect, it } from "vitest";
import {
  createDefaultRotaryConfiguration,
  getRotaryProfile,
  getRotaryRoles,
  redistributeAssignments,
  type RotaryConfiguration,
} from "../../src/core/rotary";

describe("rotary contract", () => {
  it("defaults to one connected CrowPanel slot with essential roles", () => {
    const configuration = createDefaultRotaryConfiguration();

    expect(configuration.mode).toBe("single");
    expect(configuration.slots).toHaveLength(1);
    expect(configuration.slots[0].board).toBe("crowpanel-1.28");
    expect(configuration.slots[0].resolution).toEqual({ width: 240, height: 240 });
    expect(getRotaryRoles(configuration)).toEqual(expect.arrayContaining(["media", "launcher", "automatic"]));
  });

  it("describes mixed board capabilities without changing the logical contract", () => {
    expect(getRotaryProfile("waveshare-1.8")).toMatchObject({
      resolution: { width: 360, height: 360 },
      led: false,
      haptic: true,
    });
    expect(getRotaryProfile("generic-esp32").resolution).toEqual({ width: 240, height: 240 });
  });

  it("redistributes a disconnected optional slot to the remaining device", () => {
    const dual: RotaryConfiguration = {
      ...createDefaultRotaryConfiguration(),
      mode: "dual",
      slots: [
        { ...createDefaultRotaryConfiguration().slots[0], id: "left", placement: "left" },
        { ...createDefaultRotaryConfiguration().slots[0], id: "right", placement: "right", connected: false },
      ],
      assignments: { media: "right", launcher: "left", automatic: "right" },
    };

    const result = redistributeAssignments(dual);

    expect(result.assignments.media).toBe("left");
    expect(result.assignments.automatic).toBe("left");
    expect(result.assignments.launcher).toBe("left");
  });
});
