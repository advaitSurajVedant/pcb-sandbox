---
name: plan-builder-fast-loop-via-aa-runs-plan
description: PLAN rule — eval/jobs/aa_runs.py REFUSED a builder plan with board subsets on dev-v2-rs2 (no suite json); spec the builder's own committed job script (code step, then launch step) until the runner is fixed
metadata:
  type: project
---
Tried 2026-10-22 (pcb-oz62 step 47): a builder fast loop through the committed Referee batch runner eval/jobs/aa_runs.py
with a builder plan (per-run "boards" subsets, cpus, own ids) FAILED its dry run: the subset validator looks for a suite
json named after the run's suite, and dev-v2-rs2 has none (eval/suites/ holds dev-v2.json only; the Referee's own plans
pass because they use no subsets). The builder fell back to its own script (router/fr_keepout/post_retry_fast.py), +1 step.

**Why:** tools/gpu-run only starts scripts under router/ or eval/ that are committed with no later changes there, so a
new job script always costs a code step before the launch step.

**How to apply:** until a Referee fix lets aa_runs validate subsets on rs2 suites (a possible small Referee task), budget
code step + launch step for any builder fast loop. Check every builder job script for the suite's scoring way: the router
writes no routed.kicad_pro/.kicad_dru, so a self-check on routed.kicad_pcb must copy the input's rule files beside it
first (see [[review-builder-job-self-score-missing-rule-file]]). Freerouting runs 1 thread (eval/baselines/freerouting.py
THREADS=1), so ~11 router processes on 16 CPUs do not oversubscribe.
