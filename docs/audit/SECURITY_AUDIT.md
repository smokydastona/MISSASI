# MISSASI Security Audit

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`

---

## Security Findings

| ID | Severity | Finding | Status |
|---|---|---|---|
| H-007 | HIGH | Android nullable ConnectivityManager dereference | OPEN |
| H-008 | HIGH | Android RevokedException uncaught crash | OPEN |
| H-010 | HIGH | Unsigned release artifacts; debug APK distributed | OPEN |
| Security-01 | OPEN | PinnedTls hostname verification always returns true | Design choice; depends on QR fingerprint authenticity |
| Security-02 | OPEN | Stale/incomplete dependency licenses | `dependency-licences.json` has `unknown` for Android deps |
| Security-03 | OPEN | Notification SSRF risk if `notify_allow_private_urls = true` | FIXED — public-address policy + DNS pinning + redirect revalidation |
| Security-04 | OPEN | WireGuard path injection | FIXED — `validate_secret_path` / `validated_under` approved roots |

---

## Trust Boundaries

| Boundary | Default State | Activation |
|---|---|---|
| Gateway | Disabled | `gateway_enabled` config |
| Remote access | Disabled | Explicit configuration |
| Pairing | Required | Android companion pairing |
| Camera transport | Disabled (errors) | `camera_enabled` (not implemented) |
| Vehicle communication | Passive/read-only | Explicit authorization |
| Diagnostic endpoint | Not exposed | No diagnostic server |

---

## Secret Hygiene

No credentials, private keys, pairing secrets, authentication tokens, raw packet captures, private camera recordings, or sensitive vehicle information committed to the repository.

---

## API Limit Hardening (Reference Commit)

The reference commit `171e5f7` ("Complete MISSASI path migration and harden API limits") introduced:
- Request-size limits
- Response-size limits
- Rate limits (token bucket: 50 req/s, burst 100)
- Connection limits (BoundedSemaphore(16))
- Timeouts (10.0s request timeout, 0.5s socket read timeout)
- Authentication limits
- Resource exhaustion protections
- Malformed request handling

**Verification status:** Rate limiting implemented in `MISSASI/api/app.py:105-130,153,199-200,288-294`. Connection slots bounded at `MISSASI/api/app.py:372`. Timeout at `MISSASI/api/app.py:186,430`.

---

## Open Security Items

1. Full threat-model closure not completed
2. Authorized fuzzing report not generated
3. Reproducible release bundle verification not implemented
4. Complete SBOM/license audit for all production dependencies not completed
5. Android keystore failure handling implemented but physical-device acceptance pending
