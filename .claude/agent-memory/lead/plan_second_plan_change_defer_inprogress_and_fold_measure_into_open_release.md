---
name: plan-second-plan-change-defer-inprogress-and-fold-measure-into-open-release
description: PLAN when the human's second plan change (group routing, 2026-10-15) puts a new task first while the old line task is in progress, and adds scorer work "inside e9 if not released"
metadata:
  type: feedback
---
The builder and Referee always resume their in_progress task first, so a human "put X first" needs the old
in-progress task moved out of in_progress: `bd update <id> -s deferred` plus a note on when it resumes (not closed:
its method stayed in the new plan). Same for MY OWN "X first" rulings and side-line blocks: a bead note or P0
alone does nothing while another task of that role is in_progress (c20261014-223635: deferred mrxc+h325 for nxfh,
fpxu for the 0lqp block; reopen them at the PLAN after). To run a P2 data task's step 1 ahead of a P0 task (its output picks the P0
task's targets), I set P0/P1 for one cycle, told the builder to set the data task back to open at step end, and put
"reset priorities at the next PLAN" in my handoff. New scorer work the human puts "inside the unreleased release":
write one step order across both Referee beads (which task id each step is), one shared budget, and close the new
task with the release record.

**Why:** 2026-10-14 PLAN c20261014-204009; the line's counts restarted at 0 (the human's 6-step budget for v27
would otherwise hit the plateau window mid-task), old table archived word for word.
**How to apply:** also recompute the side line's block timing with the data step in the denominator. Env: zsh
rejects `echo =====` and `$var`/brace-quote forms in Bash; `sed -i` needs approval (use Edit); helper scripts go in
runs/lead/ (git-ignored), not /tmp. See [[plan-human-replaces-program-archive-close-and-restart-counts]].
