---
name: review-cut-background-table
description: REVIEW of a builder step whose table run was started with run_in_background and died at the step's end; how to size "foreground" in a spec
metadata:
  type: feedback
---

A spec that says "foreground, each call under 10 minutes" must hold ONE unit's worst case inside one call: add the
stages (search 300 s + each scorer routing up to 300 s), not the average. If it does not fit, the builder reaches for
run_in_background, and that task dies when the session ends (pcb-bq5 step 1, 2026-10-10: 0 of 9 rows).

**Why:** the step also held a bead closing, new code and tests, so the table started in the last minute and the
cycle paid a builder step for nothing routed.

**How to apply:**
- At the PLAN, write the worst case per board per call into the spec; over 10 min = a tools/gpu-run job (script
  committed first, so code + launch = 2 steps, see [[plan-unblock-and-tail-rewrite]]) or one board per call with the
  slow stage switched off first.
- Code + tests + a table over real boards is two steps, not one.
- REVIEW witness for "the run was cut": find with -printf '%TT' on the run folder (newest file time against the
  commit time), find -newermt under runs/builder runs/wt runs/eval, one uptime; no ps needed.
- A fix under router/ in the same step as a gpu-run launch blocks the launch (tree must equal HEAD): order them.
- STATUS line swap that worked: Edit small substrings first, then head -n 6 + part file + tail -n +8 | head -n 47 +
  Next part file into runs/lead, wc -l, cp. See [[review-ledger-surgery]].
