---
name: plan-count-rows-before-trusting-job-eta
description: A handoff's job end time can be far off; count the job's written rows (wc -l rows.jsonl) and their rate before deciding to stop it or to queue the main bet behind it
metadata:
  type: feedback
---
Count a running job's finished rows and their rate at PLAN before trusting a handoff's end time.
E292 (10-31): the builder's handoff said the spread job ends ~18:15; wc -l showed 116/128 at 17:12 (15 rows per
12 min), so it ends ~17:30. I almost stopped it (gpu-run --stop) to free the slot for the main bet E296.

**Why:** stopping loses in-flight rows; waiting for a wrong ETA starves the main bet for cycles while spend runs out.
**How to apply:** `wc -l` the job's rows file (path in the reading script) and compare with the last count; then chain
the gated main-bet launch into the other bead's step end ("if --status says finished, launch"), see
[[plan-slot-held-chain-two-jobs]].
Second case, E298 r2 (10-31 18:30): STATUS said "about 35 minutes"; the launcher (40 lines) is ONE srambo run and
round 1's run.json had route_s 430.5, so it ends ~18:40. For a single-run job: rg the launcher for loops/arms and
read the previous run's route_s; put the real ETA in the read bead so the builder reads it in the same step.
