const COLOR = /^#[0-9a-f]{3,4}$|^#[0-9a-f]{6}(?:[0-9a-f]{2})?$/i;

const COLOR_KEYS = [
  "surface", "surface_raised", "surface_active", "text", "text_muted", "border", "accent", "warning", "attention", "success", "link", "focus",
  "surface_glass", "accent_soft", "background_glow", "background_glow_secondary", "ambient_color", "text_on_accent"
] as const;

const STRING_KEYS = [
  "glass_fill", "glass_highlight", "glass_shadow", "hero_gradient", "display_font_family", "motion_style", "surface_contrast"
] as const;

const NUMBER_KEYS = [
  "base_size_px", "line_height", "radius_rem", "border_width_px", "page_rem", "gap_rem", "card_padding_rem", "glow_opacity", "blur_px", "shadow_opacity", "motion_scale"
] as const;

export type ThemeTokens = Record<string, unknown>;
export type ThemeVariables = Record<`--missasi-${string}`, string>;

export function themeToCssVariables(tokens: ThemeTokens): ThemeVariables {
  const variables: Record<string, string> = {};
  for (const key of COLOR_KEYS) {
    const value = tokens[key];
    if (value === undefined) continue;
    if (typeof value !== "string" || !COLOR.test(value)) throw new TypeError(`${key} must be a safe color`);
    variables[`--missasi-${key.replaceAll("_", "-")}`] = value;
  }
  for (const key of STRING_KEYS) {
    const value = tokens[key];
    if (value === undefined) continue;
    if (typeof value !== "string" || value.length === 0) throw new TypeError(`${key} must be a non-empty string`);
    variables[`--missasi-${key.replaceAll("_", "-")}`] = value;
  }
  for (const key of NUMBER_KEYS) {
    const value = tokens[key];
    if (value === undefined) continue;
    if (typeof value !== "number" || !Number.isFinite(value) || value < 0) throw new TypeError(`${key} must be a non-negative number`);
    const suffix = key === "base_size_px" || key === "border_width_px" || key === "blur_px" ? "px" : key.endsWith("_rem") ? "rem" : "";
    const variableName = key.replace(/_(px|rem)$/, "").replaceAll("_", "-");
    variables[`--missasi-${variableName}`] = `${value}${suffix}`;
  }
  return variables as ThemeVariables;
}
