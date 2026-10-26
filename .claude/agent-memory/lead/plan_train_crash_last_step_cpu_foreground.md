---
name: plan-train-crash-last-step-cpu-foreground
description: Training job crashed (torch bad_variant_access, pcbnew in same process) with 1 step left and budget already extended once: fix + CPU foreground train + read in the same step
metadata:
  type: project
---
E125 (2026-10-25 23:51): gpu-run training died exit 134 `std::bad_variant_access` right after the first loss line; out.log also showed pcbnew's "(null): No such file" lines, so pcbnew + torch in one process is the suspect. E125 was at 7/8 and already extended once (+3).

**Why:** any code fix is uncommitted until the step ends, and tools/gpu-run refuses uncommitted code, so "fix then relaunch on GPU" costs a second step plus a read step. CPU work under 30 min may run in a foreground step.
**How to apply:** spec the fix task as: reproduce with --dry fg (cuda and CPU), cache features in a pcbnew process, train in a torch-only process; if full training fits ~20 min on CPU, train fg and do the read task in the same step (dep read on fix). Done-when has (a) model+read or (b) fix only. Move side arms (D003 bundle arm) to the follow-up exp instead of a 2nd extension. See [[plan-train-code-uncommitted-launch-next-step-budget]].
