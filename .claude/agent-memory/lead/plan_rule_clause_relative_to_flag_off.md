---
name: plan-rule-clause-relative-to-flag-off
description: When fixing a route/submit rule for a flag trial, write legality clauses relative to flag off and check the baseline passes them first
metadata:
  type: feedback
---

Write a fixed rule's legality clause as "not worse than flag off on any board" (e.g. parts outside the board), and
check the baseline passes the clause before fixing it.

**Why:** pcb-ffau's rule said "every part inside the board on all 35"; 25 boards already have parts outside under
flag off (57 parts; NRC2016 3 and still routed clean under e7), so the literal clause failed for any version. The
builder's script read it as "outside_worse = []" and I had to rule the reading at REVIEW c20261015-005223.

**How to apply:** at PLAN, before writing a clause, look up the baseline's value in the stored file (here
runs/builder/pcb-0lqp/step2.json); also say which boards a no-op leaves identical (0 swaps) so step 2 routes only
changed boards. Related: [[plan-issue-fixed-trial-count-condition-on-pipeline-placement]].
