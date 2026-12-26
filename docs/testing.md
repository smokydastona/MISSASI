# MISSASI testing

The host test suite separates deterministic protocol and service behavior from
physical acceptance. `MISSASI.vehicle.simulation.SimulatedVehicle` provides an
in-memory framed controller stream for CI. It does not read GPIO, open a serial
device, or control vehicle or camera power.

The simulator covers:

- fragmented UART frames
- heartbeat and power-state observation
- controller disconnect behavior
- opener failures
- repeated start and idempotent stop

These tests verify state handling and failure isolation only. They do not prove
ESP32 pin assignments, electrical protection, ignition sensing, watchdog
recovery, vehicle CAN compatibility, or camera behavior.

Run the focused checks with:

```sh
python -m unittest tests.test_simulated_vehicle tests.test_vehicle_link tests.test_vehicle_protocol tests.test_coordinator
```

Run the full host suite with:

```sh
python -m unittest discover -v
```

A full-suite failure caused by the AndroidHarness Linux runtime or an unavailable
host facility must remain distinct from a product test failure. Record the
failing test and environment limitation rather than promoting capability
status.
