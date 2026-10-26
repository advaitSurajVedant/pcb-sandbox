---
name: plan-diagnose-arm-void-and-double-step-count
description: Diagnose step finds one pre-ruled arm is void (its filter removes 0, E138 arm B) and the builder logged 2 exp steps in one cycle → drop the arm, extend budget once, pre-rule a replacement arm in the read task
metadata:
  type: feedback
---
When a diagnose's step 1 shows one of its pre-ruled arms changes nothing on the stored input (E138: plan copper had 0 DRC errors, so arm B "strip DRC-bad copper" removed 0 and equals arm A), drop that arm from the launch task (retitle, run the other arm only) instead of spending gpu time on a duplicate.
Also check `lab.py exp show` steps[].cycle: the builder can log two exp steps in one cycle (E138 2/2 after one builder step), so the budget runs out before the real run. Extend once (`exp budget --add 2 --why`) covering the read plus one pre-ruled extra arm.

**Why:** a void arm reads the same as its twin and decides nothing; the double count would otherwise force a stop before the deciding run.
**How to apply:** put the replacement arm (E138: plan wires handed to Freerouting as protected, only if A lands in the middle band) in the read task's notes with "code + dry, make a p0 launch task, don't launch same step" ([[plan-train-code-uncommitted-launch-next-step-budget]]). Put the read's defer (estimated job end) in the launch task's Done when ([[plan-read-ready-at-launch-defer-to-job-end]]).
