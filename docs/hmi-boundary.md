# Godwit HMI boundary

MISSASI communicates with Godwit through typed HMI commands and state. The boundary is implemented in `MISSASI/platform/hmi.py` and intentionally contains no GPIO, UART, display, touch, or vehicle transport code.

Physical input adapters must normalize rotary and button events, apply per-control debounce, and emit `HmiCommand` values. The Godwit client may render `HmiState` and invoke declared commands, but it must not call internal MISSASI transports.

This is a software contract. Physical controls, touchscreen response, brightness, day/night behavior, and display startup remain unverified until the selected hardware is connected and tested.
