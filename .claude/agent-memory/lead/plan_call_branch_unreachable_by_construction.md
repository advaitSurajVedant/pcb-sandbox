---
name: plan-call-branch-unreachable-by-construction
description: Read-bead call gate "vias <= plain" unreachable when the arm adds vias by design (E497 22 seed vias); also lab.py over-budget only warns
metadata:
  type: feedback
---
Before a long job runs, check each pre-registered call branch can be reached given what the arm adds by construction.
E497: arm B hands 22 via-in-pad seed vias, so "vias <= plain's" could never pass; respecced to plain+22 and designer 285,
plus a DRC row for the seed vias (protected copper FR won't repair).

**Why:** a branch that can't pass reports a miss that says nothing, after hours of job time.
**How to apply:** when a launch step reports what the arm adds (vias, fixed wires), re-read the read bead's gate against it.
Also: `lab.py exp step` over budget only warns (line ~473); when the counter overstates (a step logged twice in one
cycle), keep the budget and tell the builder not to log a launch-only continuation, instead of a 2nd extension.
Launch refused on an uncommitted launcher (gpu-run): the launch slips one step; re-defer the read bead to an absolute time.
