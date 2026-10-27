---
name: plan-duplicate-budget-correction-counts-as-extension
description: Before a "correction, not an extension" budget raise, check the exp history for an earlier correction of the same double log; a repeat counts as the one extension (E167 → stop, use test to new E177)
metadata:
  type: feedback
---

A budget "correction" for a double-logged builder step must be checked against the experiment's history first:
E167 got +1 at 01:17 and again at 06:39 for the same double log (cycle 20261027-010726, step 1). The second raise
was in effect its one extension, so at 7/7 with the gate passed (2/3) and the use test unrun, it had to stop.

**Why:** the budget rule allows one extension; a duplicate correction hides it and the reviewer reads it as a fudge.

**How to apply:** before `lab.py exp budget` with "correction", run `lab.py exp show E<n>` and look for an earlier
budget line naming the same cycle. If the experiment ends at budget with a passed gate and an unrun use step, stop it
with the gate numbers in the lesson and open a new experiment (budget 3, --why-new "first use in the router", a
plain-guess arm with the same number of changes) — see [[plan-over-budget-after-one-extension-stop-new-exp-for-unrun-form]].
