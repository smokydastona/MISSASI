# MISSASI Task Dependency Graph

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`  
**Source:** REMEDIATION_ROADMAP.md, MASTER_EXECUTION_CHECKLIST.md

---

## Dependency Graph (Phase → Task → Dependencies)

```
Phase 0 (Critical Blockers):
  T0-01 → T0-02 → T1-03
  T0-03 → T0-05 → T4-01 → T4-02 → T4-03 → T4-04 → T4-05 → T4-06
  T0-04 → T0-08 → T2-02 → T3-01 → T3-02 → T3-03 → T3-04
  T0-06 → T2-01 → T3-01
  T0-07 → T2-03 → T2-06 → T3-02 → T11-02
  T0-08 → T2-05 → T3-02 → T11-01
  T0-09 → T14-04
  T0-10 → T8-04 → T11-03 → T12-01

Phase 1 (Camera Discovery - Hardware Blocked):
  T1-01 → T1-02 → T1-03 → T1-04 → T1-05 → T1-06 → T1-07
  T1-03 → T5-01 → T5-02 → T5-03 → T5-04 → T5-05 → T5-06
  T1-04 → T5-03 → T6-08
  T1-05 → T1-06 → T13-05
  T1-06 → T1-07 → T13-05

Phase 2 (Core Platform):
  T2-01 → T3-01
  T2-02 → T3-01
  T2-03 → T3-02
  T2-04 → T3-02
  T2-05 → T3-02
  T2-06 → (none)

Phase 3 (Architecture):
  T3-01 → T3-02 → T3-03 → T3-04

Phase 4 (Hardware & Power - Hardware Blocked):
  T4-01 → T4-02 → T4-03 → T4-04 → T4-05 → T4-06
  T4-01 → T6-01 → T6-02 → T6-03 → T6-04 → T6-05 → T6-06 → T6-07 → T6-08 → T6-09

Phase 5 (Native Camera - Hardware Blocked):
  T5-01 → T5-02 → T5-03 → T5-04 → T5-05 → T5-06

Phase 6 (Commercial Parity - Hardware Blocked):
  T6-01 → T6-05
  T6-02 → (none)
  T6-03 → (none)
  T6-04 → (none)
  T6-05 → (none)
  T6-06 → (none)
  T6-07 → (none)
  T6-08 → (none)
  T6-09 → (none)

Phase 7 (Vehicle Integration - Hardware Blocked):
  T7-01 → T7-02 → T7-05
  T7-01 → T7-03 → T7-04 → T7-06

Phase 8 (Diagnostics):
  T8-01 → T8-02 → T8-03 → T8-04 → T8-05 → T8-06

Phase 9 (HMI - Hardware Blocked):
  T9-01 → T9-02 → T9-03 → T9-04

Phase 10 (Performance & Reliability - Hardware Blocked):
  T10-01 → (none)
  T10-02 → (none)
  T10-03 → (none)
  T10-04 → (none)
  T10-05 → (none)

Phase 11 (Security):
  T11-01 → T11-02 → T11-03 → T11-04

Phase 12 (Testing & Documentation):
  T12-01 → T14-01
  T12-02 → T14-01
  T12-03 → T14-01
  T12-04 → T14-06
  T12-05 → T14-05

Phase 13 (Physical Acceptance - Hardware Blocked):
  T13-01 → T14-05
  T13-02 → T14-05
  T13-03 → T14-05
  T13-04 → T14-05
  T13-05 → T14-05
  T13-06 → T14-05
  T13-07 → T14-05

Phase 14 (Release Preparation):
  T14-01 → T14-02 → T14-03 → T14-04 → T14-05 → T14-06
```

---

## Critical Path

T0-01 → T0-02 → T0-03 → T0-04 → T0-05 → T0-06 → T0-07 → T0-08 → T0-09 → T0-10 → T1-01 → T1-02 → T1-03 → T1-04 → T1-05 → T1-06 → T1-07 → T2-01 → T2-02 → T3-01 → T3-02 → T4-01 → T4-02 → T5-01 → T5-02 → T5-03 → T5-04 → T5-05 → T6-01 → T7-01 → T7-02 → T7-06 → T8-01 → T8-02 → T8-03 → T8-04 → T8-05 → T9-01 → T9-02 → T10-04 → T11-01 → T11-02 → T11-03 → T11-04 → T12-01 → T12-02 → T12-03 → T12-04 → T12-05 → T13-01 → T13-02 → T13-03 → T13-04 → T13-05 → T13-06 → T13-07 → T14-01 → T14-02 → T14-03 → T14-04 → T14-05 → T14-06

---

## Hardware-Blocked Tasks

All Phase 1 tasks (T1-01 through T1-07) and all Phase 13 tasks (T13-01 through T13-07) plus most Phase 4, 6, 7, 9, 10 tasks require physical hardware.

---

## Parallel-Executable Tasks

Phase 0: T0-01 through T0-06 (pure software fixes)  
Phase 0: T0-07 through T0-09 (Android and signing)  
Phase 2: T2-01 through T2-06  
Phase 3: T3-01 through T3-04

---

## Circular Dependency Check

No circular dependencies detected. All dependency edges point from lower-numbered phases to higher-numbered phases or within the same phase in acyclic order.
