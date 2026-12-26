# Vehicle diagnostics and power supervision

`MISSASI.vehicle.diagnostics.ReadOnlyDiagnosticSession` stores trouble codes, live PIDs, and passive CAN frames as evidence. It exposes no ECU write operation. K-Line, CAN, ISO-TP, vehicle-specific decoding, and physical transceivers remain adapter work and require bench evidence.

`MISSASI.vehicle.power.PowerSupervisorPolicy` makes conservative decisions for the ESP32 boundary: keep running, request shutdown, or emergency isolation. The policy does not touch GPIO or power circuitry. The ESP32 firmware and protected automotive power hardware must enforce the decision and report acknowledgements independently of Linux.

The vehicle observation and power supervision register entries remain E0 until board revision, pinout, electrical protection, firmware, and controlled bench tests are recorded.
