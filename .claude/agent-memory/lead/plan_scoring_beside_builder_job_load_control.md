---
name: plan-scoring-beside-builder-job-load-control
description: When the Referee scores a narrow fix while a builder job loads the machine, pre-rule the boards the fix cannot touch as a load control before any row is read
metadata:
  type: feedback
---

When a Referee scoring job runs beside a builder's long job (E169 v41 beside E161's 8-board pool, 10-27), append a load
pre-rule to the score task before rows exist: the boards the fix cannot change (v41: 49 of 56 with no thinned wires) are
the load control; if a control board clean in all bar runs goes unclean, or a time-limited board (Aleste, 120-channel)
leaves the bar's 3-run range, call it load, judge on the touched boards only, re-run the slow boards after the job ends.

**Why:** time-limited boards move under load (builder harness v40 PSLab 137 vs Referee 67), so a no-gain could be read off machine contention, not the fix.

**How to apply:** at PLAN, if `tools/gpu-run --status` shows a builder job and a Referee scoring job together, check the score task's notes for a load rule; add it with the list of touched boards. Use `bd update --append-notes`, not `--notes` (that replaces).
