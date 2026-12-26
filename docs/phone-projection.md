# Phone projection boundary

`MISSASI.platform.projection` defines the state boundary for Android Auto, CarPlay, Bluetooth hands-free calling, and reconnection diagnostics. It does not implement or claim compatibility with any vendor protocol.

The Android companion remains a diagnostic/control companion. It is not an Android Auto receiver. A future projection adapter must report protocol, transport, phone identity, reconnect attempts, microphone readiness, and echo-cancellation state through these typed models.

Projection failure must leave local audio, radio, navigation, diagnostics, and the independent reverse-camera path available. Phone numbers are represented only in redacted form in diagnostic state.
