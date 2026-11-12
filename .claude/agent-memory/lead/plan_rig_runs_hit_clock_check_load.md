---
name: plan-rig-runs-hit-clock-check-load
description: All E511 runs stopped at the clock (route_s 9856-9862 of 9872) and rig plain Aleste tracks runs-at-once (18 -> 71-75, 6 -> 54-59, champion 33-36) → diagnose E514 before any launch beside a running job
metadata:
  type: feedback
---
Before launching a second job into "free" slots, read route_s v budget_s in the running job's finished rows: if runs hit
the clock, extra load changes the running arms' numbers and confounds a seed-wise call.
**Why:** 11-11 I nearly launched E513 at pool 3 beside E511's seed 2; rows showed 6/6 runs at the time limit, and the
rig's plain gap to champion grew with concurrent runs (E510/E509/E511).
**How to apply:** read rows' route_s first; one job at a time on Aleste-class boards; a same-job arm gain on an
off-band rig is direction only, no version bead until the band gap is explained (E514). See [[plan-crossjob-harness-off-champion-gate]].
