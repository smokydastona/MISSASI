# Security status

The sample configuration contains no credentials. The implemented HTTP API
binds to loopback in every environment and exposes only health, declared
capabilities, and static dashboard assets. It has no TLS, authentication,
camera commands. The loopback API has no WebSocket endpoint; authenticated
WebSocket support exists only in the optional gateway. Camera authentication is
externally blocked by missing A810 Lite protocol evidence. The packaged MISSASI
PNG archive is static visual/UI data and does not grant hardware access.

The server bounds concurrent request handlers to 16 and client socket waits to
five seconds. Excess connections are closed rather than queued without a bound.
The dashboard bounds refresh requests, avoids overlapping polls, and clears
previous values after failures. These controls do not make the HTTP server
suitable for direct public exposure.

Command orchestration requires a classified operation, E4 or stronger evidence,
an operation-specific validator that explicitly approves its bytes payload, and
explicit user initiation for writes. Requests are serialized. Optional session
checks reject inactive, expired, and invalid snapshots without automatically
authenticating or retrying. Test-mode evidence bypass is confined to isolated
test construction and is not exposed by runtime configuration.

Remote clients require a separately secured HTTPS gateway on an access-controlled
private network or VPN; that gateway is not supplied by this package. Never
change the API bind address to make the Android companion connect. Future camera
and media integrations must validate all command and file inputs, use bounded network operations,
avoid logging credentials/session tokens, and keep camera credentials outside
version control. Treat packet captures as sensitive: redact secrets and remove
private video/GPS before preserving or sharing.

No credential storage format is invented before actual camera authentication is
known. Do not put future credentials in TOML files checked into the repository.
Keep privileged deployment configuration root-owned and logs free of raw
requests, responses, session values, and private media metadata.

## Gateway request hardening (adversarial-tested)

The gateway rejects with 400: malformed request lines, non-HTTP/1.x versions, duplicate
`Host`/`Authorization`/`Content-Length`/`Content-Type`/`Upgrade`/`Connection` headers and any
`Transfer-Encoding`. `Content-Length` must be plain ASCII digits (at most 9). POST bodies are capped
at 4 KB (64 KB for `/api/v1/assistant/*`). Assistant routes are rate limited to 30 requests per minute
per device (429). `tests/test_gateway_adversarial.py` covers malformed HTTP and WebSocket frames,
forged/expired/replayed credentials, revocation closing live sockets, scope enforcement on every
assistant route, path tricks, and the absence of any phone approval route.

## Backups and enrolled voices

Backups never include `reference.wav` or `speaker.pth` (enrolled voice material), in addition to
the existing key/credential exclusions, and restore never writes them. After a restore, re-enroll
custom voices with consent. Conversation history (`conversations.json`, redacted) is included.

## Cryptographic threat model (closure)

This section states the trust boundaries and security properties for every
crypto-bearing surface. It is documentation closure: it must be paired with the
authorized fuzzing record named in `docs/audit/RELEASE_BLOCKERS.md`. No property
below is a claim that fuzzing has been run; each row is either covered by an
executed test or marked as requiring an authorized fuzz run.

### TLS pinning

- **Assets:** the gateway's self-signed certificate and its SHA-256 fingerprint
  delivered in the QR pairing payload; the Android pinned TLS stack.
- **Trust boundary:** the QR/QR-adjacent pairing channel and the private network
  carrying the gateway's HTTPS traffic.
- **Assets at risk:** gateway identity and the credentials exchanged over it.
- **Threats:** MITM presenting a forged certificate; a certificate reissued
  with a changed fingerprint after an operator mistake; downgrade to
  unpinned TLS.
- **Controls:** the gateway uses a self-signed EC P-256 certificate
  (`MISSASI/security/tls.py`). The companion pins the SHA-256 certificate
  fingerprint from the QR code and refuses connections that do not match
  (`android/.../PinnedTls.kt`, `android/core/.../PinnedTls.kt`). A certificate
  reissue changes the fingerprint and forces re-pairing
  (`docs/diagnostics/issues.py` "Gateway certificate expiring"). The gateway
  minimum TLS version is TLS 1.2; the pin is checked before any request.
- **Residual risk:** the QR channel must be authenticated by the operator;
  a compromised QR source or a rogue Pi that re-pairs can establish a new
  trust anchor. Fuzzing of the pinned TLS handshake path is not yet run;
  record an authorized fuzz result before release.

### Device credentials

- **Assets:** the Android Keystore P-256 private key, its public half, and the
  per-device ECDSA-SHA256 enrollment/collection/refresh signatures; server-side
  opaque access and refresh tokens.
- **Trust boundary:** Android Keystore (device) to the gateway process
  (verifier) over the WireGuard/HTTPS gateway.
- **Assets at risk:** device identity, credential forgery, replay, revocation
  bypass.
- **Controls:** the private key never leaves Android Keystore
  (`android/.../KeystoreDeviceKey.kt`, `setDigests(SHA256)`, P-256,
  non-exportable). Enrollment uses a one-time 300 s challenge; collection is
  single-use; refresh rotates and a superseded refresh token revokes the whole
  family (`MISSASI/security/devices.py`). Server stores only keyed hashes of
  secrets and writes state with mode 0600. Wrong-key, wrong-context, expired,
  replayed, and revoked credentials are rejected and tested
  (`tests/test_devices.py`). The Python verifier accepts only P-256
  SubjectPublicKeyInfo DER and rejects malformed or non-P-256 keys
  (`verify_signature`).
- **Residual risk:** a compromised device OS or a Keystore key invalidation
  failure can leave a stale credential; the device must re-enroll. Fuzzing of
  malformed DER/ECDSA signatures and challenge replay is not yet run; record
  an authorized fuzz result before release.

### WireGuard

- **Assets:** the server private key and per-device WireGuard public keys;
  the tunnel's confidentiality and integrity for remote traffic.
- **Trust boundary:** gateway host (WireGuard) to the remote phone (client).
- **Assets at risk:** remote traffic confidentiality/integrity, peer
  authentication, private-key leakage.
- **Controls:** the server private key is created once with mode 0600
  (`ensure_server_key` in `MISSASI/remote/wireguard.py`), is never rendered
  into `wg.conf` (which uses `PostUp = wg set %i private-key <path>`), and is
  excluded from backups. Peer public keys are registered per device and
  reconciled; diagnostics flag a tunnel peer that is not an active permitted
  device and a key readable by other users. Remote access is off by default
  and requires an explicit private network and VPN. New tests cover key
  creation mode, idempotence, public/private key matching, config omission of
  the private key, and no leakage in logs/diagnostics
  (`tests/test_remote.py`).
- **Residual risk:** a host with root or kernel access can read the key;
  WireGuard authenticates peers by key but does not replace the gateway's
  per-device credential. Live tunnel tests (`tests/test_wireguard_live.py`)
  prove a real data path in CI with root, not on a Raspberry Pi or cellular
  path. Fuzzing of key/path/config inputs is not yet run; record an authorized
  fuzz result before release.

### Backups

- **Assets:** `MISSASI` state, media, and conversation data; restore integrity.
- **Trust boundary:** the backup destination and any storage that holds an
  archive.
- **Assets at risk:** confidentiality of archived data, integrity of restore,
  secret leakage into archives.
- **Controls:** archives are versioned, gzip-tar with a final manifest of
  SHA-256 checksums; credentials, private keys, the gateway state directory,
  `devices.json`, `remote.json`, `secret.key`, and enrolled voice material are
  never archived and restore never writes them
  (`MISSASI/recovery/backup.py`, `is_protected`). Restores verify, snapshot,
  stage, swap each root with two renames, run a health check, and roll back on
  failure. **Backups are not encrypted:** confidentiality depends on the
  destination. The threat model records this explicitly rather than claiming
  at-rest encryption. Fuzzing of malformed manifests and archive traversal is
  not yet run; record an authorized fuzz result before release.

### Android Keystore

- **Assets:** the P-256 signing identity used for pairing.
- **Trust boundary:** the Android Keystore (TEE/StrongBox where available) to
  the app.
- **Assets at risk:** private-key export, identity forgery after key
  invalidation or backup restore.
- **Controls:** keys are generated in AndroidKeyStore with `PURPOSE_SIGN`,
  P-256, and SHA-256; the private key is non-exportable. The public half is
  sent for registration. Re-pairing requires re-enrollment. Key invalidation
  or a restored backup without the key causes a load failure that surfaces as
  "not paired" rather than a silent identity mismatch.
- **Residual risk:** app compromise or rooted device can use the key while the
  app runs; Keystore non-exportability does not protect against a compromised
  app process. Physical-device evidence for the Keystore round trip is pending
  and must be recorded (device API, ABI, Android version, ROM).

### MCP

- **Assets:** repository contents, validation reports, and (in runtime mode) device status and diagnostics.
- **Trust boundary:** the MCP client process and the MISSASI service.
- **Modes:** development mode (stdio, local developer process, repository-scoped) and runtime Pi mode (disabled by default, loopback-only, authenticated).
- **Controls:** read-only by default; write tools require explicit confirmation; device scopes enforced; secrets redacted; malformed arguments rejected; no arbitrary shell execution; all calls audited; MCP never bypasses the gateway or operation broker.
- **Residual risk:** a compromised MCP client with write access could invoke approved operations; runtime mode must stay disabled unless explicitly enabled and authenticated.

### Authorized fuzzing and negative testing

Crypto-bearing endpoints: gateway HTTP/WebSocket, pairing/collection/refresh,
backup manifest and archive handling, and WireGuard key/path/config inputs.

- Executed negative tests today: malformed HTTP/WebSocket frames, forged and
  replayed credentials, scope enforcement, revocation closing live sockets,
  key/file mode checks, and signature verification negative cases
  (`tests/test_gateway_adversarial.py`, `tests/test_devices.py`,
  `tests/test_remote.py`).
- Not yet run: a bounded fuzz harness over DER/public-key parsing, ECDSA
  signature verification, challenge/refresh replay, manifest and archive
  traversal, and WireGuard configuration inputs.
- **Required before release closure:** run an authorized fuzz campaign against
  these endpoints with a recorded commit SHA, tool/corpus versions, duration,
  limits, and a disposition of every finding. Until that record exists, the
  threat-model closure for the corresponding surface is documented but not
  fuzzing-verified.

