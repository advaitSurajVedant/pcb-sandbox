---
name: plan-gate-starved-by-job-slot
description: E389's last budget step went on a launch refused because another builder job held the one slot; gate never ran, exp stopped on budget
metadata:
  type: feedback
---
A gate that needs the job slot must not wait behind another experiment's long job when it is on its last budget step
(E389 step 5 = refused launch, exit 75, because e394s2 held the slot for 2+ h; stopped 11-06, gate moved to diagnose E395).

**Why:** one builder job at a time; a refused launch still got counted as a step, and the experiment had already used
its one extension.

**How to apply:** at PLAN, when two experiments need the slot, order the launches so the one near its budget goes
first, and spec "do not count the step if the launch is refused". See [[plan-gpu-run-no-kill-job-runs-out]].
