---
name: plan-same-job-control-reversed-load-calls
description: E436 same-job control reversed "arm itself" calls made from loaded runs (120-ch floor 12 vs 18, DRC 0); don't carry pre-control arm verdicts forward
metadata:
  type: feedback
---
Calls made from loaded runs before the same-job control ("the 0.23 floor adds 47-52 violations: the arm itself") were reversed by the control: 120-ch floor 12 vs plain 18 opens, final DRC 0; ExG neck 9 vs 16; P8000 guard 19 vs 19 with equal FR1 CPU (5-7x was load). Load (31 of 32 cores) raised plain v63 opens 12→18, 9→16.

**Why:** FR's internal violation counts mid-run are not final DRC; load moves plain as much as arms.
**How to apply:** judge an arm only against a plain run in the same job; ask the builder for autopsy causes per pair (rows have only totals). Related: [[plan-parent-rows-base-needs-same-job-control]].
