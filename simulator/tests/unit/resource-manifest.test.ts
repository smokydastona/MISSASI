import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const generated = (name: string): unknown => JSON.parse(readFileSync(resolve("public/generated", name), "utf8"));

describe("canonical simulator manifests", () => {
  it("contains every built-in theme with provenance and validated tokens", () => {
    const manifest = generated("themes.json") as { schemaVersion: number; themes: Array<{ id: string; source: string; tokens: Record<string, unknown> }> };
    expect(manifest.schemaVersion).toBe(1);
    expect(manifest.themes.map((theme) => theme.id)).toEqual([
      "cotton-candy",
      "cyber-sassy",
      "high-contrast",
      "midnight-sassy",
      "moonlight",
      "pink-overdrive",
      "rose-gold",
    ]);
    expect(manifest.themes.every((theme) => theme.source.includes("MISSASI/ui/themes/builtin/"))).toBe(true);
    expect(manifest.themes.every((theme) => typeof theme.tokens.surface === "string")).toBe(true);
  });

  it("preserves capability evidence levels from validation/register.toml", () => {
    const manifest = generated("evidence.json") as { capabilities: Array<{ id: string; implementation: string; evidence: string }> };
    const camera = manifest.capabilities.find((capability) => capability.id === "camera_control");
    expect(camera).toMatchObject({ implementation: "blocked", evidence: "E0" });
  });

  it("records resource-pack provenance and animation sequences", () => {
    const manifest = generated("resource-manifest.json") as { source: string; entryCount: number; animations: Array<{ id: string; frames: number }> };
    expect(manifest.source).toBe("MISSASI/ui/resource-packs/missasi-default.zip");
    expect(manifest.entryCount).toBe(64);
    expect(manifest.animations).toEqual(expect.arrayContaining([
      expect.objectContaining({ id: "loading-spinner", frames: 12 }),
      expect.objectContaining({ id: "stale-pulse", frames: 6 }),
      expect.objectContaining({ id: "status-pulse", frames: 6 }),
      expect.objectContaining({ id: "tab-glow", frames: 6 }),
    ]));
  });

  it("records build provenance hashes without claiming hardware evidence", () => {
    const manifest = generated("build-manifest.json") as { schemaVersion: number; commit: string; buildTimestamp: string; resourcePackHash: string; evidenceRegisterHash: string; themeSchemaVersion: number };
    expect(manifest.schemaVersion).toBe(1);
    expect(manifest.commit).toMatch(/^[0-9a-f]{40}$/);
    expect(manifest.buildTimestamp).not.toBe("");
    expect(manifest.resourcePackHash).toMatch(/^[0-9a-f]{64}$/);
    expect(manifest.evidenceRegisterHash).toMatch(/^[0-9a-f]{64}$/);
    expect(manifest.themeSchemaVersion).toBe(1);
  });

  it("contains verified remote audio and honestly typed camera feeds", () => {
    const manifest = generated("simulator-media.json") as {
      schemaVersion: number;
      tracks: Array<{ id: string; url: string; mimeType: string; attribution: string }>;
      cameraFeeds: Array<{ id: string; url: string; mimeType: string; directStreamVerified: boolean; nativeMp4Verified: boolean; loop: boolean }>;
    };
    expect(manifest.schemaVersion).toBe(1);
    expect(manifest.tracks).toHaveLength(6);
    expect(manifest.tracks.every((track) => track.url.startsWith("https://") && track.mimeType === "audio/mpeg" && track.attribution.includes("SoundHelix"))).toBe(true);
    expect(manifest.cameraFeeds).toHaveLength(2);
    expect(manifest.cameraFeeds.every((feed) => feed.url.startsWith("https://") && feed.mimeType === "video/ogg" && feed.directStreamVerified && !feed.nativeMp4Verified && feed.loop === false)).toBe(true);
  });
});
