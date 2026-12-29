# Service ownership

The Raspberry Pi is the primary head unit. Android is MISSASI Remote. Shared behavior
belongs in MISSASI Core services, not in either UI.

## Ownership map

| Capability | Owner | Presentation adapter |
|---|---|---|
| Vehicle state and diagnostics | `MISSASI.core` / `MISSASI.vehicle` | Pi QML + Android Remote |
| Camera and media adapters | `MISSASI.camera`, `MISSASI.media` | Pi QML + Android Remote |
| Assistant behavior | `MISSASI.assistant` | Pi QML + Android Remote + MCP |
| Health and recovery | `MISSASI.services.health`, `MISSASI.recovery` | Pi QML + Android Remote + MCP |
| Pairing and device registry | `MISSASI.security.devices` | Pi approval + Android pairing |
| Gateway transport and auth | `MISSASI.gateway` | Android Remote + MCP |
| Operation broker | `MISSASI.management.broker` | Pi + Android + MCP |
| Touchscreen presentation | `missasi/godwit/hmi` (QML) | Pi only |
| Remote presentation | `android/` | Android only |
| AI/operator access | `MISSASI.mcp` (planned) | MCP only |

## Rule

The Pi touchscreen UI and the Android remote client are presentation adapters over
MISSASI Core services. They must not implement business logic, vehicle rules,
camera protocol handling, or safety policy. The gateway remains the security
boundary for all remote and MCP access.

## Shared schema rule

Pi, Android, and MCP must consume the same authenticated gateway snapshot and
event schemas. A change to a gateway route or event payload requires updates to:

- `MISSASI/gateway/server.py`
- `android/core` Kotlin client
- MCP tool definitions
- the corresponding contract tests in `tests/`

No presentation adapter may invent a private schema for a shared capability.
