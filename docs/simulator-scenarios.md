# Simulator scenarios

The scenario catalog is data-driven in `simulator/src/scenarios/runner.ts`. Each entry has an identifier, title, ordered typed events and a completion rule. `runScenarioStep` applies exactly one event and returns the next index, making pause, resume, single-step execution and seeded replay deterministic.

The catalog covers setup, lifecycle, driving, reverse parking, camera and dashcam faults, navigation and GPS, radio and Bluetooth, phone calls, companion pairing and loss, vehicle communication, power, thermal and storage faults, watchdog and safe-mode recovery, theme and resource failure, and reduced-motion behavior. A rejected reducer transition returns `outcome: "rejected"` and keeps the scenario index unchanged; gateway expiry uses its own `gateway.expire` event rather than reusing disconnect.
