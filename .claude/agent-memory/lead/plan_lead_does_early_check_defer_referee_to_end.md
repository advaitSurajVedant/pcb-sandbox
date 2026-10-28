---
name: plan-lead-does-early-check-defer-referee-to-end
description: Early check of a running Referee job (harness keys on first boards) can be read by the lead from runs/wt/<run>/runs/eval/.../s0/*.json, then defer the Referee task to the job end
metadata:
  type: feedback
---
When a Referee task is deferred only for an "early check" of a running job (e.g. both arms scored on the first 5 boards),
the lead can read the per-board records itself in PLAN (E189 v54, 10-28: 3 e182.json in
runs/wt/e14-v54-r1/runs/eval/<spec>/<suite>/<board>/s0/, both keys scored, 0 "not scored") and defer the task straight to
the job end. Board folder mtimes also show the pool: v54 ran boards one at a time (start times 4 min, 44 min apart).

**Why:** a systematic harness failure (E182's missing designer file) shows on every board, so 3 boards suffice; an idle
Referee step only to look costs money (idle rounds ~$13/h).

**How to apply:** use 2 `find ... -name <record>.json | xargs grep -l "not scored"` style calls (no $VAR, no for loops:
the Bash guard refuses them); write the result in the task notes; leave the full-count check (all boards, 0 not scored)
for the Referee at job end. See [[plan-referee-polls-job-skips-no-job-task]].
