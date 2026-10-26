---
name: plan-training-running-split-read-plain-arms-first
description: PLAN when a learn exp's training job just started and both remaining tasks need its model → spin off the model-free part of the read (data split, harness, plain arms) as a p0 prep task
metadata:
  type: feedback
---
When the training job has just launched (no epoch line yet) and the read task and the next arm both need the model,
the builder would idle or burn a step polling. Split the read: a p0 prep task builds the held-out set, the test
script with a pluggable chooser and runs the plain arms now, and notes the job's batch time + est. end. Then
`bd dep add <read> <prep>` and `bd dep add <next arm> <read>` (closing the launch task had left both ready).

**Why:** E125 10-25: pcb-2elp closed with the job running but no epoch time; hryt and fayo became ready while the
model didn't exist. Prep fit the remaining budget (steps 6/7/8 of 8).

**How to apply:** next PLAN, defer the read to the noted est. end (ISO UTC) if the job still runs. See
[[plan-read-ready-at-launch-defer-to-job-end]], [[plan-bd-deps-blocks-direction]].
