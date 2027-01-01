import { describe, expect, it } from "vitest";
import { createInitialSession } from "../../src/core/reducer";
import { getRotaryFace, rotaryFaceCatalog } from "../../src/components/rotary/rotaryFaces";

describe("rotary face catalog", () => {
  it("covers the standard contexts with circular display data", () => {
    const state = createInitialSession(5);

    expect(rotaryFaceCatalog.map((face) => face.id)).toEqual(expect.arrayContaining([
      "home", "media", "radio", "navigation", "climate", "phone", "cameras", "vehicle", "standby", "recovery",
    ]));
    expect(getRotaryFace("media", state)).toMatchObject({
      label: "MEDIA",
      costume: "costume-signature-headphones",
      gauge: expect.objectContaining({ kind: "ramp" }),
    });
  });

  it("keeps primary values inside the face contract for unavailable contexts", () => {
    const state = createInitialSession(6);
    const face = getRotaryFace("recovery", state);

    expect(face.value).toBe("READY");
    expect(face.sub).toContain("synthetic");
    expect(face.mascotPlacement).toBe("lower-right");
  });
});
