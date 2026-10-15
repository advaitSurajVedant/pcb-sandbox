---
name: plan-finished-run-inside-live-job
description: PLAN beside a multi-run scoring job: a run that already wrote summary.json gives the next cluster and a Referee table task while the rest run
metadata:
  type: feedback
---
At PLAN c20261015-082506 the e9 dev job (3 runs in a row) was still running, but runs/eval/<cand>-e9-r1/<suite>/summary.json
for v21 already existed (56 rows). Reading it (informational) changed the plan: 7 boards at 1-2 open and 0 errors = the
repair loop's targets; the via ring error I expected was absent on dev-v2 (placement-suite only).

**Why:** waiting for the whole job wastes a Referee step (poll, short handoff) and leaves the cluster a guess.
**How to apply:** `ls runs/eval | rg <release>` and look for summary.json per run; band per board is in
runs/referee/pcb-mrxc/s2a/<suite>/<board>/input.rules.json ("band"); runs/lead_band_count.py counts clean per band.
Give the Referee "table tool on the finished run first" (place/next launch beats it). Row fields: tiers.clean_pass,
tiers.detail.unconnected_legal, detail.counted_types. Related: [[review-read-batch-first-rows-per-side-results]].
