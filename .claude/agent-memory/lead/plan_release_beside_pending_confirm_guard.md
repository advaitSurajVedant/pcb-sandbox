---
name: plan-release-beside-pending-confirm-guard
description: PLAN: free measuring slot while a candidate's screen job runs → defer the screen task, run the approved shown-only release, with a tiers-unchanged re-score guard and a bump-after-confirm clause
metadata:
  type: feedback
---
When the Referee's screen job runs (poll-only steps) and the measuring cap has room, defer the screen task (note: lead
undefers + in_progress at job end, then it goes first) and set the deferred [measure] release in_progress. The release
bead must say: (1) re-score stored runs, every tier of every row unchanged, only the shown field added; (2) never leave
eval/ failing at step end (a later job launch runs the committed tree); (3) the bump request asks the owner to bump only
after any confirm run still to launch has ended, so the confirm stays in the bar's release; (4) program.md "no new
suites": prefer keeping suite names; a new name must be the old suite byte for byte.

**Why:** PLAN c20261021-195641-c1: v37's screen (pcb-9f4t) ran ~1 h; pcb-nc4l step 3 (structure score shown only) was
approved but planned a new rs3 suite and an eval/ move that later r2/r3 launches would run.

**How to apply:** check the release bead's design notes (rg "rs3|OVERLAY|suite" in bd show) before undeferring it.
Related: [[plan-defer-launching-task-so-no-job-step-runs-beside]], [[plan-hidden-only-release-edits-eval-tree-label]].
