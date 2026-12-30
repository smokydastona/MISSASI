const SAFE_COLOR = /^#[0-9a-f]{3,4}$|^#[0-9a-f]{6}(?:[0-9a-f]{2})?$/i;
const SAFE_NUMBER = /^\d+(?:\.\d+)?$/;
const EDITABLE_KEYS = new Set(["surface", "surface_raised", "surface_active", "text", "text_muted", "border", "accent", "warning", "attention", "success", "link", "focus", "base_size_px", "line_height", "radius_rem", "border_width_px", "page_rem", "gap_rem", "card_padding_rem", "surface_glass", "accent_soft", "glow_opacity", "blur_px", "shadow_opacity", "motion_scale"]);

export interface EditableTheme { readonly id: string; readonly name: string; readonly tokens: Record<string, string | number>; }

export function validateEditableToken(key: string, value: unknown): string | number {
  if (!EDITABLE_KEYS.has(key)) throw new TypeError(`unsupported theme token: ${key}`);
  if (key.includes("surface") || key === "text" || key === "text_muted" || key === "border" || key === "accent" || key === "warning" || key === "attention" || key === "success" || key === "link" || key === "focus") {
    if (typeof value !== "string" || !SAFE_COLOR.test(value)) throw new TypeError(`${key} must be a safe color`);
    return value;
  }
  if (typeof value !== "number" && (typeof value !== "string" || !SAFE_NUMBER.test(value))) throw new TypeError(`${key} must be a finite non-negative number`);
  const number = typeof value === "number" ? value : Number(value);
  if (!Number.isFinite(number) || number < 0) throw new TypeError(`${key} must be a finite non-negative number`);
  return number;
}

export function themeToToml(theme: EditableTheme): string {
  const lines = [`[theme]`, `id = "${theme.id.replace(/[^a-z0-9_-]/gi, "-")}"`, `name = "${theme.name.replace(/["\\]/g, "")}"`, "version = 1", "", "[colors]"];
  const colorKeys = ["surface", "surface_raised", "surface_active", "text", "text_muted", "border", "accent", "warning", "attention", "success", "link", "focus"];
  for (const key of colorKeys) if (theme.tokens[key] !== undefined) lines.push(`${key} = "${validateEditableToken(key, theme.tokens[key])}"`);
  lines.push("", "[theme.typography]");
  for (const key of ["font_family", "base_size_px", "line_height"]) if (theme.tokens[key] !== undefined) lines.push(`${key} = ${typeof theme.tokens[key] === "string" ? `"${theme.tokens[key]}"` : validateEditableToken(key, theme.tokens[key])}`);
  return `${lines.join("\n")}\n`;
}
