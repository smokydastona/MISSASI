# MISSASI Audit Index

## Overview
This index maps all audited files and directories to their structural and functional roles within the MISSASI system. It enables systematic coverage, dependency tracing, and verification of implementation completeness.

## File Coverage Ledger
- **MISSASI/**: Main product codebase (core, camera, vehicle, audio, video, UI, diagnostics)
- **android/**: Android companion application (build, install, companion features)
- **firmware/**: Embedded firmware for ESP32-S3 auxiliary controller
- **os-image/**: Operating system image generation and deployment
- **protocol/**: Network and communication protocol implementations
- **research/**: Experimental and prototype features
- **tests/**: Test suite across all subsystems
- **validation/**: Validation artifacts, reports, and evidence

## Structural Relationships
- **Godwit Foundation**: `missasi/godwit/` (vendored TrailCurrent foundation)
- **Android Companion**: `android/` (separate build system, API compatibility)
- **Hardware Abstraction**: `MISSASI/core/` (GPIO, UART, CAN, power), `MISSASI/vehicle/` (OBD-II, CAN), `MISSASI/camera/` (protocol, control)
- **Service Layers**: `MISSASI/gateway/`, `MISSASI/main.py`, `MISSASI/ui/`
- **Testing Scope**: `tests/` covers all subsystems with integration and unit tests

## Coverage Ledger
- **File Coverage**: Machine-readable `FILE_COVERAGE.json` (see `index171.py`)
- **Symbol Index**: Machine-readable `SYMBOL_INDEX.json` (see `index171.py`)
- **Audit Progress**: `AUDIT_PROGRESS.md` tracks phase completion
- **Findings Register**: `FINDINGS_REGISTER.md` documents all discovered issues

## Verification Status
- **PARTIALLY VERIFIED**: Static analysis, no runtime execution
- **CONFIRMED**: Runtime execution with expected behavior
- **REPRODUCED**: Verified through controlled tests
- **STATICALLY VERIFIED**: Code structure and dependency mapping
- **HARDWARE UNVERIFIED**: No physical hardware test
- **BLOCKED**: Requires physical validation
- **NOT APPLICABLE**: Justified exclusion from scope

## Audit Progress
- **Phase 0**: Repository baseline and host validation
- **Phase 1**: Domain evidence collection (camera, power, OS, companion)
- **Phase 2**: Evidence review and roadmap development
- **Phase 3**: Publication and release readiness assessment

## Critical Path
- Camera protocol discovery → Camera Control Gate → Live Preview Gate → Vehicle Integration → Release Readiness

## Dependencies
- **Godwit Foundation**: Must be audited for integration boundaries
- **Android Companion**: Must validate API compatibility and security
- **Firmware**: Must verify ESP32-S3 CAN and power interfaces
- **Camera**: Must establish protocol evidence before hardware decisions

## Audit Readiness
- **SYSTEM HEALTH SCORE**: 0-100 weighted metric (see `system_health_score.md`)
- **RELEASE READINESS**: Classified as READY/READY WITH RISKS/NOT READY/BLOCKED
- **AUTOMOTIVE DEPLOYMENT**: Meets commercial head-unit feature parity

## Deliverables
- `docs/audit/` directory with all audit artifacts
- `FINDINGS_REGISTER.md` with machine-readable `FINDINGS_REGISTER.json`
- `FILE_COVERAGE.json` with full file inventory and verification status
- `MASTER_EXECUTION_CHECKLIST.md` with task dependencies and definitions of done
- `HARDWARE_ACCEPTANCE_MATRIX.md` with physical validation requirements
- `RELEASE_ACCEPTANCE_CRITERIA.md` with measurable release criteria

## Technical Notes
- All paths are relative to `.harness/audit171/`
- Godwit foundation is under `missasi/godwit/`
- Android companion is in `android/`
- Firmware is in `firmware/` (ESP32-S3)
- Camera protocol is in `MISSASI/camera/`
- Vehicle integration in `MISSASI/vehicle/`
- OS image in `os-image/`
- Tests in `tests/`
- Validation artifacts in `validation/`
- Documentation in `docs/`
- Configuration in `config/`
- Dependencies in `pyproject.toml`

## Audit Constraints
- **FULL COVERAGE**: All files must be indexed and verified
- **EVIDENCE-BASED**: All findings must be supported by verifiable data
- **TRACEABILITY**: Every finding must link to source lines and tests
- **NO INVENTED RESULTS**: Hardware acceptance requires physical validation
- **CONSISTENT SCORING**: System health score derived from evidence-based metrics
- **NO UNVERIFIED CLAIMS**: All functionality must be demonstrated

## Audit Execution
1. **Isolate** main branch from unpublished work
2. **Index** all files with structural mapping
4. **Collect** evidence from domain subsystems
5. **Review** findings against acceptance criteria
6. **Publish** complete audit package

## Audit Constraints
- **FULL COVERAGE**: All files must be indexed and verified
- **EVIDENCE-BASED**: All findings must be supported by verifiable data
- **TRACEABILITY**: Every finding must link to source lines and tests
- **NO INVENTED RESULTS**: Hardware acceptance requires physical validation
- **CONSISTENT SCORING**: System health score derived from evidence-based metrics
- **NO UNVERIFIED CLAIMS**: All functionality must be demonstrated

## Audit Execution
1. **Isolate** main branch from unpublished work
2. **Index** all files with structural mapping
3. **Collect** evidence from domain subsystems
4. **Review** findings against acceptance criteria
5. **Publish** complete audit package

## Audit Constraints
- **FULL COVERAGE**: All files must be indexed and verified
- **EVIDENCE-BASED**: All findings must be supported by verifiable data
- **TRACEABILITY**: Every finding must link to source lines and tests
- **NO INVENTED RESULTS**: Hardware acceptance requires physical validation
- **CONSISTENT SCORING**: System health score derived from evidence-based metrics
- **NO UNVERIFIED CLAIMS**: All functionality must be demonstrated

## Audit Execution
1. **Isolate** main branch from unpublished work
2. **Index** all files with structural mapping
3. **Collect** evidence from domain subsystems
4. **Review** findings against acceptance criteria
5. **Publish** complete audit package

## Audit Constraints
- **FULL COVERAGE**: All files must be indexed and verified
- **EVIDENCE-BASED**: All findings must be supported by verifiable data
- **TRACEABILITY**: Every finding must link to source lines and tests
- **NO INVENTED RESULTS**: Hardware acceptance requires physical validation
- **CONSISTENT SCORING**: System health score derived from evidence-based metrics
- **NO UNVERIFIED CLAIMS**: All functionality must be demonstrated
