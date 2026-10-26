---
name: plan-side-by-side-pick-contention-walltime-prerule
description: When a version runs two router arms at once on each board and keeps the better (E148 v40 + plan), pre-rule a contention check and a wall-time check in the read task before launch
metadata:
  type: feedback
---
A "run both, keep the better" version (E148: Router v40 and the via-free plan in parallel, each at budget minus 12% reserve) can lose in two hidden ways: the two arms share CPU, so the v40 arm may do worse than v40 alone; and pick + scoring after the arms can overrun the board's budget (dry: 181.8 s on a 150 s budget).

**Why:** without written rules, a read would credit or blame the pick for what is really CPU contention or a timeout.

**How to apply:** in the read task, before the run: (a) per board, total wall time within the e13 budget, else one more step on the reserve; (b) v40 arm's opens vs the Referee's v40 numbers, >10% worse on 2+ boards = "contention", next step runs the arms one after the other. Report v40-arm, plan-arm, picked, wall time per board. Related: [[plan-count-double-logged-steps-before-extending]] (E148 s1 was logged twice; budget --add 1 correction).
