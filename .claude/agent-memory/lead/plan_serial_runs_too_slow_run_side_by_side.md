---
name: plan-serial-runs-too-slow-run-side-by-side
description: A many-runs data step pre-ruled STOP on per-run time (E157 planner 67-400+ s) stopped before measuring; the box has 32 cores, so spec runs side by side with a cap
metadata:
  type: project
---
E157 (learn plan order from many planner runs) hit my own pre-rule "STOP if >120 s per run" and never measured the order spread: ExG 67 s, P8000 317 s, Aleste >400 s, run one after another in the step.

**Why:** the pre-rule judged the data cost of serial runs; the machine has 32 cores (nproc), and the builder's gpu-run slot is usually busy, so in-step parallel runs (xargs -P ~24, timeout per run, under 25 min wall) are the cheap form.

**How to apply:** for any "many cheap runs" data step, spec side-by-side runs with a per-run cap and skip boards over the cap (Aleste); pre-rule on the measured quantity (spread), not on single-run wall time. Stopped E157 honoring the pre-rule and opened E158 with --why-new. E064 had found bus order didn't matter to an earlier core, so the spread gate comes before any training. Related: [[plan-designer-model-fails-our-use-self-generated-labels]].
