export interface SimulatorPreferences {
  readonly version: 1;
  readonly themeId: string;
  readonly mode: "os" | "companion" | "design" | "animation" | "engineering";
  readonly reducedMotion: boolean;
  readonly viewport: { readonly width: number; readonly height: number };
}

const SENSITIVE_KEYS = new Set(["accessToken", "privateKey", "pairingSecret", "gatewayAddress", "credentials"]);

export function encodePreferences(preferences: SimulatorPreferences): string {
  if (preferences.version !== 1 || !preferences.themeId || !Number.isFinite(preferences.viewport.width) || !Number.isFinite(preferences.viewport.height)) throw new TypeError("invalid simulator preferences");
  return JSON.stringify(preferences);
}

export function decodePreferences(payload: string): SimulatorPreferences | null {
  try {
    const value = JSON.parse(payload) as Record<string, unknown>;
    if (Object.keys(value).some((key) => SENSITIVE_KEYS.has(key)) || value.version !== 1 || typeof value.themeId !== "string" || typeof value.mode !== "string" || typeof value.reducedMotion !== "boolean") return null;
    const viewport = value.viewport as Record<string, unknown> | undefined;
    if (!viewport || typeof viewport.width !== "number" || typeof viewport.height !== "number" || viewport.width < 320 || viewport.height < 240) return null;
    if (!["os", "companion", "design", "animation", "engineering"].includes(value.mode)) return null;
    return { version: 1, themeId: value.themeId, mode: value.mode as SimulatorPreferences["mode"], reducedMotion: value.reducedMotion, viewport: { width: viewport.width, height: viewport.height } };
  } catch {
    return null;
  }
}
