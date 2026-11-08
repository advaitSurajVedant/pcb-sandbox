---
name: plan-bead-title-wait-word-idles-builder
description: A bead whose title says "after job X ends" plus an in-progress job bead made the builder idle a whole step (E453 s4, 11-08 cycle 104143)
metadata:
  type: feedback
---
Builder starts from its in-progress bead first (CLAUDE.md protocol). If that bead only polls a running job and the
other ready bead's title says "... after <job> ends", the builder reads it as blocked and idles (commit eda6938e:
only tokens.jsonl changed).

**Why:** a lost builder step; the no-job half of the work (predictor, re-table) never needed the job.
**How to apply:** when a bead mixes no-job work with a launch that waits on a slot, title it "Do now (no job): ..."
and put the wait only in the launch line; append a note on the polling bead: "while the job runs, work <bead>".
