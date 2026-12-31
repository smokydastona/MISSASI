import type { RemoteMediaConfig } from "../media/catalog";
import type { RemoteCameraConfig } from "../media/catalog";

export type RemoteMediaEntry = RemoteMediaConfig | RemoteCameraConfig;

export interface RemoteMediaManifest {
  schemaVersion: number;
  tracks: RemoteMediaConfig[];
  cameraFeeds: RemoteCameraConfig[];
  attribution: string[];
}

export async function loadSimulatorMediaManifest(): Promise<RemoteMediaManifest> {
  const response = await fetch(`${import.meta.env.BASE_URL}generated/simulator-media.json`, { cache: "no-store" });
  if (!response.ok) throw new Error(`media manifest request failed: ${response.status}`);
  const manifest = (await response.json()) as unknown;
  validateManifest(manifest);
  return manifest;
}

function validateManifest(value: unknown): asserts value is RemoteMediaManifest {
  if (typeof value !== "object" || value === null) {
    throw new Error("media manifest must be an object");
  }
  const manifest = value as RemoteMediaManifest;
  if (manifest.schemaVersion !== 1) throw new Error("unsupported media manifest schema");
  if (!Array.isArray(manifest.tracks)) throw new Error("media manifest missing tracks");
  if (!Array.isArray(manifest.cameraFeeds)) throw new Error("media manifest missing cameraFeeds");

  const seenIds = new Set<string>();
  for (const track of manifest.tracks) {
    validateMediaEntry(track, seenIds);
  }
  for (const feed of manifest.cameraFeeds) {
    validateMediaEntry(feed, seenIds);
  }
}

function validateMediaEntry(entry: unknown, seenIds: Set<string>): asserts entry is RemoteMediaEntry {
  if (typeof entry !== "object" || entry === null) throw new Error("media entry must be an object");
  const e = entry as Record<string, unknown>;
  if (typeof e.id !== "string" || e.id.trim() === "") throw new Error("media entry missing id");
  if (seenIds.has(e.id)) throw new Error(`duplicate media entry id: ${e.id}`);
  seenIds.add(e.id);
  if (typeof e.title !== "string" || e.title.trim() === "") throw new Error(`media entry ${e.id} missing title`);
  if (typeof e.url !== "string" || !e.url.startsWith("https://")) throw new Error(`media entry ${e.id} must use https://`);
  if (typeof e.mimeType !== "string") throw new Error(`media entry ${e.id} missing mimeType`);
  if (typeof e.simulatedHardwareId !== "string") throw new Error(`media entry ${e.id} missing simulatedHardwareId`);
  if (typeof e.loop !== "boolean") throw new Error(`media entry ${e.id} missing loop`);
  if (e.kind === "camera") {
    if (typeof e.cameraPosition !== "string") throw new Error(`camera ${e.id} missing cameraPosition`);
    if (e.directStreamVerified !== undefined && typeof e.directStreamVerified !== "boolean") {
      throw new Error(`camera ${e.id} directStreamVerified must be boolean`);
    }
  }
}
