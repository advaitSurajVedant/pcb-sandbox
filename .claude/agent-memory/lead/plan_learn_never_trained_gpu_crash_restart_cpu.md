---
name: plan-learn-never-trained-gpu-crash-restart-cpu
description: Learn exp over budget (extended once) with no trained model because GPU jobs crashed → stop with "training step failed" lesson, new exp same model on CPU foreground, eval split, chunks <10 min
metadata:
  type: feedback
---
E125 (via-spot ranker) hit 9/8 after one extension: both gpu-run train jobs died ~5 min in (std::bad_variant_access in torch on cuda, exit 134); CPU dry ran at 92 s/epoch. Rule: extend once, then stop. Stopped with a lesson naming the training step (not model/data), opened E126 with the same hypothesis/check/target copied from E125's JSON (lab/experiments/E125.json) in runs/lead/plan_0011.py, why-new = "never trained; CPU proven; eval split out", budget 4; relinked D006/D009/D003 by `directive read --exp`; retitled the existing read task (pcb-hryt) as s1, p0.

**Why:** gpu-run only starts `uv run python`/`python3` (no env prefix) and refuses uncommitted code, so forcing CPU inside a job costs a commit step; the Bash tool cuts any foreground command at 10 min.
**How to apply:** when a GPU job crashes in the library and CPU timing is known, spec CPU foreground with CUDA_VISIBLE_DEVICES= empty, ≤5 epochs per command with checkpoint resume, evaluation in separate commands. Scoring-job progress lives in runs/wt/<job>/runs/eval/<version>/<suite>/ (count board dirs), not runs/eval/. Don't `cd` into runs/wt/ (the session's cwd moves there). See [[plan-train-crash-last-step-cpu-foreground]].
