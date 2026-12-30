import { themeToCssVariables, type ThemeTokens } from "../shared/theme";

export interface ThemeManifestEntry {
  readonly id: string;
  readonly name: string;
  readonly source: string;
  readonly sha256: string;
  readonly tokens: ThemeTokens;
}

interface ThemeManifest {
  readonly schemaVersion: number;
  readonly themes: readonly ThemeManifestEntry[];
}

export async function loadThemeManifest(): Promise<ThemeManifest> {
  const response = await fetch(`${import.meta.env.BASE_URL}generated/themes.json`, { cache: "no-store" });
  if (!response.ok) throw new Error(`theme manifest request failed: ${response.status}`);
  const manifest = await response.json() as ThemeManifest;
  if (manifest.schemaVersion !== 1 || !Array.isArray(manifest.themes)) throw new Error("unsupported theme manifest");
  return manifest;
}

export function applyTheme(theme: ThemeManifestEntry): void {
  const variables = themeToCssVariables(theme.tokens);
  for (const [name, value] of Object.entries(variables)) document.documentElement.style.setProperty(name, value);
  document.documentElement.dataset.theme = theme.id;
}
