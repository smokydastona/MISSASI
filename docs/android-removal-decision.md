# Android removal decision

The Android app is currently **MISSASI Remote**, not a second head unit. It must not
be removed until all of the following are true:

1. Pi pairing and re-pairing work locally without Android.
2. Pi recovery remains usable when the main UI is degraded.
3. Remote status and diagnostics have a tested replacement client or MCP path.
4. Emergency actions have a tested replacement path.
5. Device enrollment no longer depends on Android Keystore.
6. Remote administration is intentionally out of product scope.
7. The MCP interface is not being used as an unsafe substitute for a mobile client.

Until then, removing Android would remove the only implemented secure remote
client and reduce operational recoverability.

## Current status

- Pi owns the complete in-vehicle experience.
- Android is narrowed to remote status, alerts, diagnostics, assistant, WireGuard,
  and recovery.
- Shared behavior is documented as belonging to MISSASI Core services.
- MCP provides controlled development and operations tools.
- Android Keystore pairing and remote diagnostics are still the only implemented
  secure remote client.

## Decision

Keep Android in the repository as MISSASI Remote. Revisit removal only after the
replacement criteria above are met and evidenced.
