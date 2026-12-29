# MISSASI Recommended Open-Source Integrations

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`

---

## Integration Recommendations

No specific open-source integrations have been evaluated against MISSASI implementation. The following categories should be evaluated during remediation:

| Function | Candidate Projects | Evaluation Status | License | Platform | Integration Complexity |
|---|---|---|---|---|---|
| Audio server | PipeWire, ALSA, PulseAudio | Not evaluated | Various | Linux | MEDIUM |
| DSP | CamillaDSP | Not evaluated | GPL | Linux | MEDIUM |
| Bluetooth | BlueZ, PipeWire | Not evaluated | GPL/LGPL | Linux | MEDIUM |
| GNSS | gpsd | Not evaluated | BSD | Linux | SMALL |
| Navigation | OsmAnd, MapLibre, GraphHopper | Not evaluated | Various | Android/Linux | LARGE |
| CAN | SocketCAN, can-utils | Not evaluated | GPLv2 | Linux | SMALL |
| OBD-II | obdii-gpio, python-obd | Not evaluated | Various | Python | SMALL |
| Media player | GStreamer, VLC/libvlc | Not evaluated | LGPL/GPL | Linux | MEDIUM |
| Video decode | FFmpeg, VA-API, V4L2 | Not evaluated | Various | Linux | MEDIUM |
| UI framework | Flutter, Qt, Electron | Not evaluated | Various | Cross-platform | LARGE |
| Provisioning | cloud-init, Ansible | Not evaluated | Various | Linux | SMALL |
| OTA updates | RAUC, swupdate | Not evaluated | GPLv2 | Linux | MEDIUM |
| Container runtime | Docker, Podman | Not evaluated | Apache | Linux | MEDIUM |

---

## Integration Evaluation Template

For each proposed external project, the following must be documented:
- Repository URL
- License
- Maintenance status
- Relevant functionality
- Platform compatibility
- Integration approach
- Dependency implications
- Security implications
- Estimated integration complexity
- Existing MISSASI functionality it would replace or extend
- Reasons for adoption or rejection

**No integrations have been adopted or rejected at this audit baseline.**
