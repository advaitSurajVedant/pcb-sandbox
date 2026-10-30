---
name: plan-train-step-slot-held-foreground-short-epochs
description: E228 step 2 wrote training code, then tried gpu-run (refused: code uncommitted, and the builder slot was held by E229's job) - step lost; spec foreground runs with epochs cut to fit 600 s
metadata:
  type: feedback
---
When the builder's gpu-run slot is held by another builder job, a training step must run in the foreground, and the
spec must say how: one Bash call per phase (train / heldout / targets), timeout 600000, epochs cut so each fits under
~9 min (E228: 8 epochs ~14 min, so 4).

**Why:** E228 step 2 (10-30) wrote router/learn/viaspot/e228_nc.py and tried `tools/gpu-run`: refused (uncommitted
code), and it would have been refused anyway (one job per role, e229d running). Nothing trained; a step used.

**How to apply:** in a learn bead written while a builder job runs, write the exact foreground commands with the epoch
count and the 600 s limit; never "launch by gpu-run" unless `tools/gpu-run --status` shows no builder job. See
[[plan-second-referee-job-one-per-role]], [[plan-launch-spec-gpurun-scripts-dir-refused]].
