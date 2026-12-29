# MISSASI Test Coverage Audit

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`

---

## Test Execution Results (Local Environment)

| Check | Command | Result | Notes |
|---|---|---|---|
| Compile | `python -m compileall -q MISSASI tests` | PASS | All Python source compiles |
| Focused tests | `python -m unittest tests.test_camera tests.test_api tests.test_resource_pack -v` | FAIL (1 error) | `RemoteDisconnected` in camera test |
| Full suite | `python -m unittest discover -v` | FAIL | Import errors + `cryptography` ABI mismatch |
| Firmware native tests | `bash firmware/tools/run_native_tests.sh` | FAIL | `clang++` path issue (`-cc1` expected absolute path) |
| Wheel build | `python -m pip wheel --no-deps --wheel-dir out .` | PASS | Wheel builds successfully |
| Ruff format | `ruff format --check MISSASI tests` | UNAVAILABLE | `ruff: command not found` |
| Ruff lint | `ruff check MISSASI tests` | UNAVAILABLE | `ruff: command not found` |
| Android Gradle | `./gradlew :core:test` | BLOCKED | Missing Java 17 toolchain locally |

---

## Test Modules Blocked by cryptography ABI

| Module | Status | Reason |
|---|---|---|
| tests.test_broker | BLOCKED | `EVP_PKEY_cmp` symbol unresolved |
| tests.test_companion | BLOCKED | `EVP_PKEY_cmp` symbol unresolved |
| tests.test_devices | BLOCKED | `EVP_PKEY_cmp` symbol unresolved |
| tests.test_gateway | BLOCKED | `EVP_PKEY_cmp` symbol unresolved |
| tests.test_gateway_adversarial | BLOCKED | `EVP_PKEY_cmp` symbol unresolved |
| tests.test_remote | BLOCKED | `EVP_PKEY_cmp` symbol unresolved |
| tests.test_system_memory | BLOCKED | `EVP_PKEY_cmp` symbol unresolved |

---

## Coverage Gaps

1. **No Android instrumented tests** — only JVM unit tests and emulator smoke test
2. **No firmware HIL tests** — native tests compile but have path issues locally
3. **No hardware-in-the-loop tests** — requires physical hardware
4. **No fault-injection tests** — not implemented
5. **No long-duration stability tests** — not implemented
6. **No protocol parser fuzzing** — not implemented
7. **No camera protocol tests** — no camera implementation exists

---

## Test Quality Concerns

1. Some tests verify mocks instead of behavior (assistant/character tests)
2. Full pytest cannot collect 8 modules due to environment ABI mismatch
3. CI `python` job reports OpenSSL/cryptography/cffi pairing and runs blocked modules
4. No test for camera recording independence
5. No test for vehicle communication safety policies
