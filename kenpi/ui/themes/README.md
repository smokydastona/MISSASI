# Kenpi resource packs and themes

A theme is a directory containing one `theme.toml` file. The packaged `default` theme is always available. Additional themes may be installed below the configured theme directory:

```text
/var/lib/kenpi/themes/forest-night/theme.toml
```

Select a theme in the `[kenpi]` configuration:

```toml
theme = "forest-night"
theme_directory = "/var/lib/kenpi/themes"
```

The loader accepts only schema version 1, known keys, safe colors, bounded numeric values and a small allowlist of local font stacks. It generates `/static/theme.css` from validated values. It does not load user CSS, HTML, JavaScript, remote fonts or arbitrary files.

If a theme is missing or invalid, Kenpi serves the packaged default theme and exposes the selected result through `GET /api/v1/theme`.
