# A810 Lite Probe Matrix

All entries below are **unverified probe candidates** derived from documented
sibling 70mai cameras (A500S / A500S+ DR2500, M300, Dash Cam Pro, Mini MIDRIVED05,
Dash Cam 1S). None have been confirmed against A810 Lite hardware.

Per MISSASI rules:
- Read-only routes are probed first.
- Mutating routes remain default-off until reproduced on the unit.
- No protocol behavior is assumed without independent verification.

## Endpoints and ports

| Endpoint / Port | Method / Protocol | Source model | Auth / params | MISSASI safety tier | Status |
|---|---|---|---|---|---|
| `192.168.0.1:21` | TCP port scan | A500S / A500S+ (DR2500) | None (scan only) | Safe read-only probe | unverified probe candidate |
| `192.168.0.1:23` | TCP port scan | A500S / A500S+ (DR2500) | None (scan only) | Safe read-only probe | unverified probe candidate |
| `192.168.0.1:80` | TCP port scan | A500S / A500S+ (DR2500) | None (scan only) | Safe read-only probe | unverified probe candidate |
| `192.168.0.1:554` | TCP port scan | Dash Cam Pro / M300 | None (scan only) | Safe read-only probe | unverified probe candidate |
| `192.168.0.1:8080` | TCP port scan | — | None (scan only) | Safe read-only probe | unverified probe candidate |
| `/cgi-bin/BindByBanya.cgi` | HTTP GET (:80) | A500S / M300 | `-timestamp`, `-signkey` (magic string) | Pairing handshake | unverified probe candidate |
| `/cgi-bin/UserconfirmByBanya.cgi` | HTTP GET (:80) | A500S / M300 | `-timestamp`, `-signkey` (polls -6674 → 0) | Pairing poll | unverified probe candidate |
| `/cgi-bin/getdeviceattr.cgi` | HTTP GET (:80) | A500S / A500S+ / Mini | `-timestamp`, `-signkey` (token) | Safe read-only probe | unverified probe candidate |
| `/cgi-bin/getAllMenu.cgi` | HTTP GET (:80) | A500S+ / Dash Cam Pro | `-timestamp`, `-signkey` (token) | Safe read-only probe | unverified probe candidate |
| `/cgi-bin/getsdstate.cgi` | HTTP GET (:80) | Mini / Dash Cam Pro | `-timestamp`, `-signkey` (token) | Safe read-only probe | unverified probe candidate |
| `/cgi-bin/getfilecount.cgi` | HTTP GET (:80) | A500S+ / M300 | `-timestamp`, `-signkey` (token) | Safe read-only probe | unverified probe candidate |
| `/sd/` | HTTP GET (:80) | Dash Cam Pro / M300 | Unauthenticated on Pro | Safe read-only probe | unverified probe candidate |
| `rtsp://192.168.0.1:554/livestream/12` | RTSP (:554) | Dash Cam Pro / M300 | Unauthenticated preview | Safe read-only probe | unverified probe candidate |

## Mutating endpoints (default-off, NOT probed)

| Endpoint | Method / Protocol | Source model | Auth / params | MISSASI safety tier |
|---|---|---|---|---|
| `/cgi-bin/photo.cgi` | HTTP GET (:80) | Dash Cam Pro / Mini | `-timestamp`, `-signkey` (token) | Mutating — keep default-off |
| `/cgi-bin/record.cgi?&-cmd=start` | HTTP GET (:80) | Dash Cam Pro / Mini | `-timestamp`, `-signkey` (token) | Mutating — keep default-off |
| `/cgi-bin/setaccessalbum.cgi?&-enable=0` | HTTP GET (:80) | Dash Cam Pro / Mini | `-timestamp`, `-signkey` (token) | Mutating — stops recording, keep default-off |
| `/cgi-bin/Config.cgi?action=set&property=...` | HTTP GET (:80) | Dash Cam 1S (192.72.1.1) | None on 1S (CVE-2025-6525) | Mutating — keep default-off |

## Signing algorithm (documented, unverified on A810 Lite)

```
MAGIC = "73VpsAfdety8FDd0"

Pairing:
  1. key1 = md5(userId + MAGIC)
  2. GET /cgi-bin/BindByBanya.cgi?-usr=<userId>&-signkey=<key1>
     -> {"ResultCode":"0","Result":{"Token":"<token>","timestamp":"<ts>"}}
  3. key2 = md5(timestamp + MAGIC)
  4. Poll /cgi-bin/UserconfirmByBanya.cgi?-timestamp=<ts>&-signkey=<key2>
     until {"ResultCode":"0"}

Post-pairing:
  cgi_part = "<basename>?<paramsAndTimestamp>"
  signkey = md5(cgi_part + token)
  Example: GET /cgi-bin/getdeviceattr.cgi?-timestamp=<ts>
      signkey = md5("getdeviceattr.cgi?-timestamp=<ts>" + token)
```

## How to verify

Run against a unit on its hotspot Wi-Fi (192.168.0.1 reachable):

```bash
python -m MISSASI.tools.a810_probe --host 192.168.0.1
```

Expected JSON output includes port scan results, pairing handshake result,
read-only CGI responses, and RTSP OPTIONS response. Any non-200 HTTP status,
missing token, or `ResultCode != 0` means the endpoint is not confirmed on this
unit.

## Sources

- [geo-chen/70mai](https://github.com/geo-chen/70mai) — Dash Cam 1S CVE research, RTSP and HTTP file listing
- [XuZhen86/70MaiM300Toolbox#1](https://github.com/XuZhen86/70MaiM300Toolbox/issues/1) — A500S+ pairing, signing, getfilecount behavior
- [Sr-bgb/70mai_http_to_sftp](https://github.com/Sr-bgb/70mai_http_to_sftp) — Android app protocol docs, CGI endpoints
- [alu.dog reverse-engineering write-up](https://alu.dog/posts/reverse-engineering-the-70mai-android-app/) — Signing algorithm details
- [http://linux-chenxing.org/boards/dashcamlite.html](http://linux-chenxing.org/boards/dashcamlite.html) — Dash Cam Lite SD-card boot documentation (older hardware)
