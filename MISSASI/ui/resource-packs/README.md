# MISSASI PNG resource packs

`missasi-default.zip` is the shipped example resource pack. It contains PNG assets for every visual dashboard element and PNG frame sequences for the default animations.

The archive contains:

- `manifest.toml`: schema, element paths, dimensions and animation frame lists.
- `elements/*.png`: replaceable visual surfaces, navigation states, capability states and icons.
- `animations/<name>/frame-XX.png`: replaceable animation frames.
- `README.md`: replacement guidance.

Keep each manifest path and declared dimension when replacing an asset. Semantic text remains HTML so the dashboard stays accessible; the PNG pack controls the visual skin, icons, panels, states and animation frames.

The packaged archive is also available from the running loopback API at:

```text
/static/missasi-default.zip
```
