import { describe, expect, it } from "vitest";
import { themeToCssVariables } from "../../src/shared/theme";

describe("SassyGlass theme bridge", () => {
  it("maps canonical theme tokens to browser variables without unsafe code", () => {
    const variables = themeToCssVariables({
      surface: "#101820",
      surface_raised: "#16202a",
      text: "#eef4f7",
      accent: "#9bd5ff",
      base_size_px: 18,
      line_height: 1.5,
      radius_rem: 0.75,
      motion_scale: 0,
    });
    expect(variables["--missasi-surface"]).toBe("#101820");
    expect(variables["--missasi-base-size"]).toBe("18px");
    expect(variables["--missasi-motion-scale"]).toBe("0");
  });

  it("rejects unsafe values instead of creating executable CSS", () => {
    expect(() => themeToCssVariables({ surface: "url(javascript:alert(1))" })).toThrow(/safe color/i);
  });
});
