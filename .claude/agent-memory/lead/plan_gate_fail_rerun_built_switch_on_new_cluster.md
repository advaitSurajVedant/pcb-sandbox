---
name: plan-gate-fail-rerun-built-switch-on-new-cluster
description: PLAN at a "park unless it registers" gate that failed while a human question with default (b) is open: rerun the already-built switch on a never-targeted cluster (runner --boards, no code) before parking; supersede the old conditional screen
metadata:
  type: feedback
---

When a line's gate fails on its targets (no version) and parking it would leave no line of program.md's list open
while the [human] question's default keeps that line, don't park yet: list the line best's unclean boards from the
Referee's stored rows (one small script, scoreboard/tools/e9_tables.is_clean("place", row)), pick the never-targeted
near boards (1-7 opens in every run), and rerun the BUILT switch on them through its committed runner's --boards
option (no new code -> close + launch in one builder step, then defer). Park at that read if none is clean.
Re-point the conditional screen: close the old one (`bd close --force`, it is blocked by the old task) and create a
new one depending on the new builder task and the pending champion task.

**Why:** c20261016-212342: js7-on-r1 fixed 0 of 3 early-finishing targets; 5 other near boards (FlashProgrammer,
VariableGainAmplifier, clock_cb2, Driverino-Shield, USB-C-Screen-Adapter) had never been tried; js7_fast.py already
took --boards, so the test cost one launch instead of a build+launch pair. Crossing-cut levers already exist in the
placer (placer.py crossings, local_move.py, --slot-swap, --group-lineup): rg before speccing an "uncross" lever.

**How to apply:** fold the old task's close into the new task's PART 0; pair it with a P2 no-job task (data) for
the step after the launch. Related: [[plan-defer-launching-task-so-no-job-step-runs-beside]],
[[review-last-line-parks-ask-human-with-default]].
