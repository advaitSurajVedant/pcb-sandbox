---
name: review-exact-value-acceptance-needs-repeat-runs
description: REVIEW/PLAN of a scorer fix: before writing "board X back to value V" as an acceptance check, ask for 2-3 repeat scorings of X — a KiCad report at its type limit is thread-dependent (74Logic .535714 vs .544643)
metadata:
  type: feedback
---
An exact-value acceptance check ("74Logic T2 back to .544643", R10) was itself one draw: kicad-cli 9.0.8 returns a
different subset of a type's errors on each run once that type reaches its limit (clearance 499, soft: 516-530 seen),
so pruning and T2 move on the same file. The Referee found it only because it repeated the board.

**Why:** R10's check passed by luck; the moving board had nothing to do with R10's change (counted type, rerun never ran).

**How to apply:** when a ruling's acceptance names one board's exact number, add "scored 3 times, identical" first;
if a number moved between two scorer versions, ask "does it move on a repeat of the same code?" before ruling a cause.
Fix pattern ruled in R11: complete any capped type on tiles + sort before pruning. See
[[review-check-script-red-vs-ruling-and-rerun-adds-only]].
