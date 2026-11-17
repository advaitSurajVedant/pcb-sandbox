---
name: plan-early-arm-read-from-candidate-log
description: v73 Referee job ran without a bead; boards serial, per-arm pick readable mid-job from candidate.log e565 line
metadata:
  type: project
---
The Referee launched the v73 job (e14-v73-r1234, 11-17 12:39 PST) with no score bead; I created pcb-yikby deferred to the ETA.
Boards run one at a time (Aleste t1 12:41-15:16, 2.6 h of 2.75 h budget), so the ETA is the sum of board budgets x runs (~17 h for 4 runs).
Per-arm numbers are readable mid-job: last line of runs/wt/e14-v73/runs/eval/<run>/<suite>/<board>/s0/candidate.log, key e565.

**Why:** lets the lead rule a pre-registered arm stop before the verdict (memory: rule from job output).
**How to apply:** at each PLAN during a two-arm job, grep e565 lines for the stop boards; informational only in STATUS. See [[plan-two-arm-pick-parallel-not-half-time]].
