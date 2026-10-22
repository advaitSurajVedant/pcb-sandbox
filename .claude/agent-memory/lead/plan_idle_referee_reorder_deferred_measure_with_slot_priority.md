---
name: plan-idle-referee-reorder-deferred-measure-with-slot-priority
description: PLAN with every line parked and the Referee idle — re-check a measuring task deferred "at the cap"; order it as spec step, then launch only when no router screen waits
metadata:
  type: feedback
---
When the Referee has nothing ready and a program.md-required measuring task was deferred for a reason that no longer
holds (pcb-l0hq pin-v37 move, deferred "measuring at the cap", 10-22 c040123 at 2 of 20), order it: step a = the eval/
spec (no launch: gpu-run runs committed files only), step b = bare launch ONLY when no Referee job runs and no router
version waits for its screen, step c = read, pre-ruled against a parked line's reopen clause.

**Why:** idle Referee steps are free capacity, but one job per role means a ~55-min measuring job can delay the active
line's screen; the slot rule keeps method work first. Also: a bead's stale WHEN in the DESCRIPTION can stop a fresh
builder even when notes override it — rewrite the description (python bd call), not only append notes.

**How to apply:** count the steps against the cap (1 in 5 of the last 20) before ordering. Pre-create the next version's
build task with a bd dep on the check that rules it when every non-void outcome gives the same build (pcb-axzf on f1t0).
Related: [[plan-defer-launching-task-so-no-job-step-runs-beside]], [[review-recount-measuring-share-from-commits]].
