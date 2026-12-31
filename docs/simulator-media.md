# MISSASI simulator media

The simulator loads media on demand from external HTTPS sources. Media is not bundled in the repository.

## Audio

SoundHelix example tracks 1–6 are available under the SoundHelix example-use permission. Credit SoundHelix and T. Schürger.

Source and permission: <https://www.soundhelix.com/audio-examples>

Each track is declared as `audio/mpeg` in `simulator/public/generated/simulator-media.json`.

## Camera feeds

The two currently verified camera feeds are Wikimedia Commons OGV recordings:

- [Dashcam Recording (urban)](https://commons.wikimedia.org/wiki/File:Dashcam_Recording_(urban).ogv), direct URL: `https://upload.wikimedia.org/wikipedia/commons/e/ea/Dashcam_Recording_%28urban%29.ogv`
- [Panorama II daylight dashcam](https://commons.wikimedia.org/wiki/File:Dashcam_recording_example_-_Panorama_II_BlackBox_Dashcam_daylight.mp4.ogv), direct URL: `https://upload.wikimedia.org/wikipedia/commons/e/eb/Dashcam_recording_example_-_Panorama_II_BlackBox_Dashcam_daylight.mp4.ogv`

Both are marked CC0 on their source pages and support byte-range requests. They are **not MP4**; the manifest declares `video/ogg` and `nativeMp4Verified: false`.

No freely licensed direct MP4 recording of an actual reversing maneuver has been verified. The simulator therefore labels these feeds as simulated camera content and does not describe them as bumper-mounted reverse footage.

## Runtime behavior

- The manifest is fetched lazily when Media or Cameras opens.
- Native HTML5 `<audio>` and `<video>` elements perform playback.
- Playback errors, stalls, buffering, and autoplay failures remain visible in the simulated session state.
- Camera guidelines are rendered by MISSASI and are independent of the remote video.
- Fullscreen uses the browser Fullscreen API when available.
- External hosts may change, reject hotlinking, or become unavailable; the UI reports those failures instead of treating them as hardware evidence.
