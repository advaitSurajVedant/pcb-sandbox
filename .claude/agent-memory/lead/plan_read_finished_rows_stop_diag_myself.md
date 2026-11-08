---
name: plan-read-finished-rows-stop-diag-myself
description: When a diagnose job has finished and its rows hold the cause split, the lead stops the exp at PLAN and closes the read bead, saving a builder step (E436/E433 11-08)
metadata:
  type: feedback
---
A diagnose job's rows.jsonl already had per-arm causes (classes), DRC and load (E436 c1), but the read bead (write s3.md) stayed open at P0. I read the 6 rows at PLAN, stopped E436 and E433 with numeric lessons, and closed the bead.

**Why:** a builder step just to tabulate 6 rows delays the main bet; the brief caps the builder's time, not the lead's reading.
**How to apply:** at PLAN, if a diagnose job ended, print row keys first (fields differ: drc_errors not drc), check DRC/shorts and secs_over_budget before calling a win, then stop and close. Also: a load finding taints Referee comparisons against quiet-day base runs → append a load note to the referee beads. See [[plan-same-job-control-reversed-load-calls]].

- 11-08 E464: peeking finished screen rows at PLAN (120-channel 86 vs plain 12 opens) → block the waiting referee bead until the builder read says BUG/REAL; an exp already extended once goes to stop + new exp on BUG, not a 2nd extension.
