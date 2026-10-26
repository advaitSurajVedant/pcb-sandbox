---
name: plan-diagnose-job-ended-early-slot-free-fold-launch
description: PLAN finds a deferred read's job already ended and a deferred launch waiting on that slot → lead reads the per-board JSON, stops the diagnose, launch becomes STEP 0 of the main bet's new task, read deferred to job end
metadata:
  type: feedback
---
At PLAN 20261025-172419 E106's job had ended 20 min before its read task (y1ni, deferred 00:50Z) and E108's launch (2v3o, deferred 00:45Z) waited on the same builder slot.
Did: `tools/gpu-run --status <id>` showed exit=0; the out.log summary listed empty arms (other exps' arms, n=0) — the real rows were in runs/builder/e077/<tag>.json (board, arm, opens, shorts, errors). Read it myself, exp stop with per-board numbers, closed the read task, undeferred the launch and put it as STEP 0 of the main bet's new p0 task (description "close pcb-2v3o there"), then `bd defer` the job's read task --until ISO UTC (launch + ~100 min).
**Why:** saves a builder step, uses the free slot at once, and keeps the main bet on the next builder step.
**How to apply:** at PLAN, check the job status of every deferred read before trusting its defer time; n=0 arms in a launcher summary are usually arms of other experiments, check the rows file. Also: a "both halves meet the bar" diagnose can still be board-dependent; write each board's numbers in the lesson. Related: [[plan-job-ended-rule-clear-lead-reads-and-stops]], [[plan-slot-frees-main-launch-before-side-read]].
