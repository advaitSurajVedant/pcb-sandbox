---
name: plan-over-budget-after-one-extension-stop-new-exp-for-unrun-form
description: Exp at budget after its one extension, its changed form built but never run (E148 seq arms, launch refused uncommitted) → stop with lesson on the tested form, new exp (budget 3) for the run; check history for double corrections
metadata:
  type: feedback
---
When an experiment reaches its budget after its one extension and the form the extension paid for was built but never ran
(E148, 10-26: side-by-side arms over time on 6/6 boards; the one-after-the-other form dried in s5, s6 spent on a launcher
gpu-run refused uncommitted), stop it with a lesson on the form that did run, and open a new experiment (E154, budget 3:
launch, read+register, spare) whose --why-new names the change; relink every directive the stopped one carried in the same PLAN.

**Why:** "extend once" is the rule; a second extension hides a failed form, a new record keeps both lessons honest.
Also: E148's +2 at 16:44 re-corrected a double log already corrected at 14:23, so the record's budget was 1 too high.

**How to apply:** before any `exp budget --add` correction, read the history for an earlier correction of the same
cycle's double log. Don't claim a mechanism in a directive plan without checking it (the take-back undoes single nets,
not bundles; D003 plan corrected). Related: [[plan-count-double-logged-steps-before-extending]], [[plan-train-code-uncommitted-launch-next-step-budget]].
