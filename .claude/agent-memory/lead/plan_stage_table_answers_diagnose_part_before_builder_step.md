---
name: plan-stage-table-answers-diagnose-part-before-builder-step
description: Before a diagnose task runs, check the Referee's per-stage tables (runs/referee/<task>/summary.txt) — they may already answer one of its options; also give a Referee job with no task a read task
metadata:
  type: feedback
---
A diagnose task listing options (a)/(b)/(c) may already have one answered by an earlier Referee per-stage read.
E093 (Aleste, 10-24): runs/referee/tp8m/summary.txt showed 743 opens right after the Freerouting import and ~749
through every later stage, so "(c) a later stage of ours removes wires" was excluded before the builder step.

**Why:** saves a builder step and keeps the step on the open options.
**How to apply:** at PLAN, rg the board in runs/referee/*/summary.txt; append-notes the finding to the task.
Also: when gpu-run --status shows a Referee job and `bd list` has no referee task to read it (Referee commit says
"no claimed task"), create a p2 read task so its output is not wasted. See [[plan-check-score-task-deps-point-at-builder-read]].
