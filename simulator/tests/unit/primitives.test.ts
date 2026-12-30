import { describe, expect, it } from "vitest";
import { stateLabel } from "../../src/components/primitives";

describe("SassyGlass primitive states", () => {
  it("uses readable labels for every safety-relevant state", () => {
    expect(stateLabel("not-verified")).toBe("Not verified");
    expect(stateLabel("permission-denied")).toBe("Permission denied");
    expect(stateLabel("stale")).toBe("Stale");
    expect(stateLabel("success")).toBe("Success");
  });
});
