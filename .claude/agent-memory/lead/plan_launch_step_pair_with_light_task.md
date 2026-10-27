---
name: plan-launch-step-pair-with-light-task
description: A launch-only builder step (gpu-run + 60 s second status) leaves turns idle; pair it with a light CPU task queued behind it (E167 launch + E173 autopsy, 10-27)
metadata:
  type: feedback
---
When the builder's next step is only a job launch (gpu-run, then a second status at least 60 s later), put the next
light task (a 1-step diagnose, CPU-light) into the same step: launch first, do the light task while the job starts,
then the second status and close the launch. Raise the light task to the same priority and say in both notes that the
launch closes first if turns run out.

**Why:** E167's launch slipped one step (code had to be committed first, 32227a08) and E173 sat queued behind it; one
step can carry both, saving a cycle (~$1-2) and getting the main bet's diagnose sooner.

**How to apply:** at PLAN, if a p0 task is "launch + status" and a light off-cap diagnose is ready, append notes to
both (order: launch, light task, second status). Two lab.py exp steps are fine because they are different experiments.
Related: [[plan-train-code-uncommitted-launch-next-step-budget]].
