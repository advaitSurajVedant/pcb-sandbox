---
name: plan-idle-rounds-defer-inprogress-and-dep-ready
description: Driver runs a round every ~4 min while any builder task is in_progress or any builder/referee task is ready, even when all wait on a job; park them
metadata:
  type: feedback
---
When every builder/referee step must wait on a running job, the driver still runs a full round (lead PLAN ~$0.7) every
~4 min if tools/cycle.py nothing_ready() is false: a builder bead in_progress, or any ready builder/referee bead
(referee in_progress does not count). Seen 10-27 08:56-09:15 (4 empty rounds; pcb-hxt1 in_progress, pcb-sqqr ready).

**Why:** idle rounds burn the daily budget and the owner's D005 wants progress, not polling.

**How to apply:** at PLAN, if the builder slot is held and its next task can only start at job end: set it open and
`bd defer <id> --until <job end Z>` (note "re-defer 20 min if still running"); a task that needs another's result
gets `bd dep add <task> <needed>`, not an Order line. Then confirm `bd ready -l role:builder/referee` is [] and no
builder in_progress. Again 10-27 21:46/21:54: referee pcb-30cz ready while its slot was held → 2 empty Referee
rounds. Don't dep a scoring task on a multi-run task that stays open (30cz on sqqr = blocked until v40 run 3): defer
both to the job end instead. Related: [[plan-in-progress-read-job-running-reopen-defer]], [[plan-check-defer-time-utc-vs-local]].
