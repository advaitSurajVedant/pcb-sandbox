---
name: plan-launcher-in-done-when-not-notes
description: Builder closed pcb-fmhl (E099) on its description's "Done when" (registered) and skipped the launcher that only the lead's notes asked for; put launchers/dries in the description's Done when
metadata:
  type: feedback
---
A builder closes a task on the description's "Done when"; work asked only in `bd update --append-notes`
(e.g. "this task = change + router/eXXX_launch.py + dry") gets skipped. E099 10-25: fmhl registered v49
without router/e099_launch.py, so the next task's STEP 0 (gpu-run launch) had nothing to launch.

**Why:** cost one builder step and a budget extension (E099 3->5).

**How to apply:** when a note changes what "done" means, rewrite the description (`bd update -d`) or make a
new task whose Done when names the file ("router/eXXX_launch.py exists and its dry wrote summary.json; exact
launch cmd in close -r"). On a skipped launcher: new p0 launcher task, make the launching task depend on it
(`bd dep add`), read task blocked-by the next 2 builder tasks, Referee score task blocked-by release + read.
Related: [[plan-launch-script-uncommitted-extend-and-gate-read]], [[plan-builder-one-task-per-step-block-the-other]].
