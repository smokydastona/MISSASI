# MISSASI UI design tokens

MISSASI themes use the MISSASI dashboard token contract. User themes provide TOML values; the service validates them and emits CSS custom properties. Raw user CSS, HTML and JavaScript are never loaded.

## Colors

| Token | Default | Use |
|---|---|---|
| surface | `#101820` | Page background |
| surface_raised | `#16202a` | Navigation and raised panels |
| surface_active | `#253542` | Active navigation state |
| text | `#eef4f7` | Primary text |
| text_muted | `#b7c8d1` | Secondary text |
| border | `#536775` | Borders |
| accent | `#9bd5ff` | Focus and active accents |
| warning | `#ffbf69` | Stale or warning state |
| attention | `#ffd166` | Not-verified state |
| success | `#8ee3a1` | Available state |
| link | `#9bd5ff` | Links |
| focus | `#9bd5ff` | Keyboard focus |

## Type

- `font_family`: one of the safe local stacks defined by the theme loader.
- `base_size_px`: 12–32 pixels; default `18`.
- `line_height`: 1.0–2.5; default `1.5`.

## Space and shape

- `radius_rem`: 0–4 rem; default `0.75`.
- `border_width_px`: 0–8 pixels; default `1`.
- `page_rem`: 0–8 rem; default `1`.
- `gap_rem`: 0–8 rem; default `0.75`.
- `card_padding_rem`: 0–8 rem; default `1`.

## SassyGlass built-ins

The packaged theme collection is:

- `midnight-sassy` (default visual direction)
- `pink-overdrive`
- `cotton-candy`
- `moonlight`
- `cyber-sassy`
- `rose-gold`
- `high-contrast`

Each built-in keeps the semantic state colors distinct. Theme selection does not enable hardware, camera, vehicle, assistant, gateway, or remote features.

## Effects

Validated schema-v1 themes may provide an `[effects]` table:

| Token | Range | Use |
|---|---:|---|
| `surface_glass` | hex color | translucent glass surface color |
| `accent_soft` | hex color | atmospheric accent wash |
| `glow_opacity` | 0–1 | decorative glow intensity |
| `blur_px` | 0–64 | glass backdrop blur |
| `shadow_opacity` | 0–1 | decorative elevation shadow |
| `motion_scale` | 0–2 | UI motion scale; `0` disables decorative movement |

Missing effect values use safe defaults. Raw CSS, HTML, JavaScript, remote fonts, and executable assets remain forbidden.

## Contrast note

The default text on the default surface is intended for body text. Built-in themes are reviewed as named presets; custom themes are user-controlled, so the loader validates token syntax and ranges but does not claim WCAG compliance for arbitrary color combinations.
