---
name: plan-gate-decided-before-job-ends
description: Pre-registered gate became unreachable mid-job (E517 dfr 5+6 >= rings 11 with 1 arm left) → stop the gated exp now, turn the read bead into the verdict step
metadata:
  type: feedback
---
When partial arm rows already make a pre-registered gate impossible (E517 11-12: HEADROOM needed dfr <= rings-3; rings 5/2/4 = 11, dfr 5+6 = 11 with s2 pending), stop the gated experiment (E518) at this PLAN, close its bead with --force (it is blocked by the read bead), and append to the read bead that it is now the source experiment's verdict step.
**Why:** waiting for the read bead wastes a cycle and leaves a dead builder bead that goes ready.
**How to apply:** each PLAN with a running job, read `gpu-run --status` arm rows against the gate; then run the same ceiling (designer copper v plain, same job) on the next board before any own lay (E520 karabas). Also: `lab.py exp new` takes --hypothesis (not --idea); `exp budget` takes --add N --why.
