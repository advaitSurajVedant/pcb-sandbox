---
name: plan-launch-spec-gpurun-scripts-dir-refused
description: Launch bead spec'd "tools/gpu-run ... scripts/e216_job.py" → gpu-run refused (scripts/ not allowed, code uncommitted); main bet lost a step (E216 f55a, 10-29)
metadata:
  type: feedback
---
A launch task whose gpu-run command points at scripts/*.py, or at code written in the same step, fails: gpu-run runs only committed files under router/ or eval/. E216's launch (pcb-f55a) lost a whole builder step this way; the builder wrote router/e216_launch.py and the driver committed it after the step.

**Why:** the rule was in STATUS Risks ("job tool runs only committed scripts under router/ or eval/") but my spec copied the builder's scripts/ path without checking.

**How to apply:** before writing a launch bead, check the command's path is under router/ or eval/ and `git log -1 -- <path>` shows it committed. If the builder must still write the wrapper, the launch is the NEXT step's first command, not the same step. See [[plan-builder-background-bash-dies-spec-foreground]].
