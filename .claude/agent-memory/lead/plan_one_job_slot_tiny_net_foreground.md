---
name: plan-one-job-slot-tiny-net-foreground
description: PLAN rule - gpu-run takes one job per role and only a clean router/; launch the job as the step's first call, and run a tiny training (<10k rows MLP) in the foreground on CPU instead of queueing it for the job slot
metadata:
  type: feedback
---
A builder step can launch at most one gpu-run job (one per role) and only while router/ has no uncommitted files.
Spec the launch as the step's FIRST call, before any router/ edit. A small model (E060: 9k rows, 64-32 MLP) trains in
seconds on CPU: run it in the foreground (`tools/q uv run python ...`), not as a second job behind a router job.

**Why:** E059/E060 10-23: plan "two batches + training job" in one step left batch b and the training unrun
(the E060 files dirtied router/, one slot); the owner's D004 ("run the training") waited another cycle.

**How to apply:** when two experiments share a builder step, give the job slot to the long run; anything under
~10 min CPU goes foreground. Also: lab.py may log 2 steps for one builder step on one exp (E060 2/4 after 1 step).
Related: [[plan-launch-step-pairs-with-other-experiment]].
