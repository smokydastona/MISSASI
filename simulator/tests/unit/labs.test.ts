import { describe, expect, it } from "vitest";
import { themeToToml, validateEditableToken } from "../../src/modes/design/themeEditor";
import { animationFramePath, nextFrame } from "../../src/modes/animation/catalog";

describe("Design Studio and Animation Lab", () => {
  it("exports only compatible validated theme tokens as TOML", () => {
    expect(themeToToml({ id: "custom", name: "Custom", tokens: { surface: "#101820", base_size_px: 18 } })).toContain("surface = \"#101820\"");
    expect(() => validateEditableToken("surface", "url(javascript:bad)")).toThrow();
  });

  it("keeps animation playback deterministic and rooted in generated resources", () => {
    expect(nextFrame(5, 6, true)).toBe(0);
    expect(nextFrame(5, 6, false)).toBe(5);
    expect(animationFramePath("status-pulse", 0)).toContain("generated/assets/animations/status-pulse/frame-00.png");
  });
});
