---
name: plan-launcher-inputs-spread-across-referee-runs
description: A launcher copying board inputs from one Referee run folder breaks; v71 boards are spread over q1/t1/t2/t3 (E555 s2 died at start)
metadata:
  type: project
---
Referee run folders (runs/eval/<version>-t1 etc.) keep only that run's boards: v71 t1 had 7 (no ExG, no pwm; those are in q1). E555's launcher hard-coded t1 and died at once, yet the builder's handoff said "launched (~2 h)".

**Why:** one builder step and one budget step lost (E555 3->4).
**How to apply:** in a launch spec, tell the builder to resolve each board by glob over all the version's run folders, assert inputs exist before the pool, and confirm the job is running (status + first log growing) before handing off. At PLAN, check `tools/gpu-run --status` of any "launched" job before trusting the handoff. See [[plan-launch-two-steps-circular-gate-note]].
