# Simulator architecture

- `src/core/types.ts`: typed session, event and evidence contracts.
- `src/core/reducer.ts`: pure deterministic state transitions and fault recovery.
- `src/core/store.ts`: subscription-based shared session store.
- `src/adapters/manifest.ts`: generated manifest loading and CSS token application.
- `src/modes/`: design, animation and scenario logic.
- `src/components/`: shared SassyGlass primitives.
- `scripts/generate_resources.py`: provenance-preserving build-time synchronization from canonical MISSASI themes, resource packs, QML inventory and validation register.
- `src/app/App.tsx`: presentation and event dispatch only; it does not implement hardware adapters.

The browser is an adapter over the session contract. Production Android, Python and Godwit implementations are not executed in the browser and are not represented as native runtime execution.
