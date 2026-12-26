# Automotive AI intent gateway

`MISSASI.intelligence.intents.AutomotiveIntentGateway` is the boundary for an optional local AI computer. It accepts only declared intent names, validates required arguments, rejects shell/transport/vehicle-write arguments, and returns a result that still requires local service approval.

The gateway does not execute commands, open transports, control a vehicle, or make the AI computer a prerequisite for essential operation. Audio, navigation, display, diagnostics, and camera services remain responsible for their own authorization and safety checks.
