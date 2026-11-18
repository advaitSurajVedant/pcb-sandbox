---
name: plan-portfolio-arm-fields-shared
description: Two-arm wrapper per-arm JSON (v73 t2): errors identical A v B is expected (FR count static), runtime_s per arm but identical to 0.1 s on karabas/mppt/Control; arm A not repeatable (Aleste 20->28)
metadata:
  type: feedback
---
v73 (E565) t2 e565 JSON: errors identical A/B on every board (expected: FR violation count is static per board, see [[plan-fr-violation-count-is-static]]). runtime_s differs on P8000/srambo/tiny (so measured per arm) but is identical to 0.1 s on karabas/mppt/Control (open question, pcb-xruyx item 6) and Aleste (both at budget wall). Arm A not repeatable (Aleste 20 at t1, 28 at t2) while B repeated v72 exactly, so the override of the load-bound stop rests on B alone.

**Why:** reading a static or shared field as a per-arm measurement raises non-issues or hides real ones.
**How to apply:** before ruling on per-arm numbers, check which fields can differ at all; re-state an override's basis when one of its legs falls. See [[plan-wrapper-deletes-arm-logs]].
