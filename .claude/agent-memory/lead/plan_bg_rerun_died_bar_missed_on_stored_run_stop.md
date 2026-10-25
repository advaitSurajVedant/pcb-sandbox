---
name: plan-bg-rerun-died-bar-missed-on-stored-run-stop
description: Last-step rerun started in the background via a .sh wrapper died (1 of 39 rows); if the run already read misses the bar plainly, stop the exp instead of extending to relaunch
metadata:
  type: feedback
---
When a builder's last-step measurement was started in the background inside its step (a `.sh` wrapper slips past the
no-background hook, which looks for `uv run`/`python`), check rows count and empty per-board logs: no growth for 2+ min
past the per-board budget = dead. If the run already in hand misses the pre-ruled bar plainly (E085: bar "2 boards
clean in 2 of 3 runs", r3 had 0 boards at 0 opens), stop the exp with the lesson naming the failing part, close its
builder and referee tasks, and give the slot to the waiting bet the same PLAN (E088). Every new spec says: "never start
a run in the background inside your step; long runs only via tools/gpu-run".

**Why:** extending to relaunch r1/r2 via gpu-run costs 2 builder steps for a bar that r3 already rules out.
**How to apply:** at PLAN, when a handoff says "launched in background, no results yet". See [[plan-job-ended-rule-clear-lead-reads-and-stops]].
