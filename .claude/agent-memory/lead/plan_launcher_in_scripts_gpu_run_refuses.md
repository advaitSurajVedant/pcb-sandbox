---
name: plan-launcher-in-scripts-gpu-run-refuses
description: Launch beads that name scripts/X.py for tools/gpu-run fail (router/ or eval/ only, committed); also how to tell LOAD from wrapper in a two-arm read
metadata:
  type: feedback
---
A launch bead whose command is `tools/gpu-run ... scripts/<x>.py` will be refused: gpu-run starts only router/ or eval/
scripts, as committed (tools/gpu-run lines 134-140). Costs a step each time (E567 12-05, again E573 12-05).

**Why:** the driver commits after the step, so moving the script and launching it are always two builder steps.

**How to apply:** at PLAN, `ls` the launcher named in each launch bead. If it sits in scripts/, spec "move to router/" + "launch" as two steps and add one to the budget.

Also: the pre-registered rule said LOAD = arm A alone 10 and in the pair 14. Before ruling LOAD, diff the arm's info.json against the run alone: budget_s, freerouting_cap_s, job_timeout_s, threads, extra_fr_args and fr_final. In E567 all settings matched, and Freerouting alone ended at 26 unrouted (the same score as v71) against 42 in the pair. So the arms really were sharing the machine, not hitting a wrapper bug.
