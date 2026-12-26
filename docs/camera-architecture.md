# Independent camera architecture

`MISSASI.camera.parking.IndependentParkingCamera` models the safety-critical reverse-camera path separately from the 70mai dashcam protocol and MISSASI service lifecycle.

The path has explicit reverse-active, signal-loss, no-frame, live-frame, and stale-frame states. It does not open a camera device or claim a decoder exists. A physical adapter must feed signal and frame observations into this policy and must remain operational when MISSASI, Godwit, the network, or the optional AI computer is unavailable.

A810 Lite control, stream decoding, recording, and media access remain separate evidence-gated capabilities. No simulated frame or host test promotes the parking-camera register entry beyond E0.
