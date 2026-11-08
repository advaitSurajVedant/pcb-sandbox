---
name: plan-stop-closed-exp-jobs-and-dupes
description: At PLAN, a closed experiment's still-running builder job blocks the one-job-per-role slot (E448 job blocked E450 launch); also check the brief for duplicate exps I created (E452 = E451)
metadata:
  type: feedback
---
When closing an experiment whose builder job still runs, put "tools/gpu-run --stop <id>" in the next builder bead.
**Why:** 11-08 E448 got its verdict but its Aleste job (07:38) kept the builder's single gpu-run slot, so E450's launch was refused a whole cycle. The same PLAN had created E451 twice (E452, similar 0.97).
**How to apply:** at PLAN, `tools/gpu-run --status <id>` for the builder job named in the last handoff; if its exp is closed, spec the stop first. After `exp new`, check the brief once for a duplicate and `exp stop` it.
