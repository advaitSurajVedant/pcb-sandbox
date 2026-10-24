---
name: plan-ceiling-rule-met-slots-full-diagnose-bridge
description: PLAN when a ceiling test meets its rule (next main bet = build it ourselves) but 3 experiment slots are full: diagnose exp (doesn't count) measures our own version of the ceiling's piece
metadata:
  type: feedback
---
Ceiling test passes its pre-ruled bar (E082 bus arm: designer buses + v48 clean 3/3) while 3 slots are full (main bet still
scoring) → don't stop a live bet; open a `--lever diagnose` exp (budget 2) that runs OUR existing code for the ceiling's piece in
the same harness (new arm), core-only foreground measure + dry in step 1, launch as STEP 0 of the next builder task.
**Why:** the main bet's slot frees only at the Referee's verdict; a diagnose doesn't count toward 3, and E065/E059 had already
shown our bus core lays too little — the gap needed a number before a fix bet.
**How to apply:** lead reads the job rows itself and closes the read task (`lab.py exp step` is builder-only, so put the
numbers in the bd close reason); re-link the directives to the new exp with `directive read --exp`. See [[plan-job-ended-rule-clear-lead-reads-and-stops]].
