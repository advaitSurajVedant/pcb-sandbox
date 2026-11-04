---
name: plan-run-reader-on-partial-rows-at-plan
description: Run a gate reader on a running job's partial rows at PLAN; E359 reader crashed (total_s None) and a row had coverage 1.194 > 1, caught before job end
metadata:
  type: feedback
---
At a PLAN while a long job runs, run its gate reader on the partial rows (one call).
**Why:** E359 (11-04 15:40) e359_read.py crashed on a lay.json timing with total_s=None, and PICA showed coverage 1.194 > 1; the builder's own partial read had passed earlier rows. Found with the job still running, so the fix took the idle builder slot instead of a step after the job.
**How to apply:** the bead spec for a reader says "done when it runs on partial rows"; check the per-board coverage stays <= 1 before trusting a pooled gate. See [[plan-stage-table-needs-seconds-per-stage]].
