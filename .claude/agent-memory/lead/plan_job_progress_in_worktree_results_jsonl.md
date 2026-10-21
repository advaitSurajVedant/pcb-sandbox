---
name: plan-job-progress-in-worktree-results-jsonl
description: A Referee gpu-run job's progress is the line count of runs/wt/<plan name>/runs/eval/<run>/<suite>/results.jsonl, not runs/eval/ or out.log
metadata:
  type: reference
---
A Referee suite job launched from a plan.json (eval/jobs/aa_runs.py) runs in its own worktree (plan.json "worktree",
e.g. runs/wt/e10-v34-r1). Its out.log can be empty and runs/eval/ has nothing new while it runs.
Progress = `wc -l runs/wt/<name>/runs/eval/<router@version-run>/<suite>/results.jsonl` (rows done of the suite's boards).
Board folders there hold s0/fr-work (the stage boards the structure check reads).

**Why:** PLAN c20261021-163308-c1 spent 4 turns finding it (no $(...) allowed in Bash, so no one-liner with ls -t).
**How to apply:** read plan.json's "worktree" key, then the wc -l above, in one call. See [[plan-turn-budget-raw-rows-go-to-beads]].
