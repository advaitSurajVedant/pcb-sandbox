---
name: review-record-step-and-stored-file-word-names-version
description: REVIEW of a release record step (human-applied eval change, new tree rule) beside a stored-file measure whose fixed word orders the next version
metadata:
  type: feedback
---

REVIEW c20261012-080431: the Referee recorded release h2 and ruled a tree rule; the builder's no-routing measure read PLACER-SHORT, whose fixed consequence is "the next PLAN orders placement-v6".

**Record step.** Run the Referee's rule tool on HEAD myself: it can only pass after the driver's commit of the step (the step's own eval/RELEASES edit dirties the status), so the Referee could only simulate it. Confirm "no scoring module loads a changed file" with one `rg -l <module> eval scoreboard/tools router -g '*.py'`. Read the canary line in its runs/logs file; say which test suites I did not rerun. Close the request bead that blocks the launch in the REVIEW, then `bd ready` to see the launch is ready. Give the guard's wording the Referee asked for as a note on the deferred bead.

**Word that orders a version.** Recount it from the files (one check.py), then write the reach beside the consequence, because the next PLAN reads "build the version":
- count physical sites, not DRC entries (5 shorting_items = one pad on one footprint);
- unclean boards with T2 = 1 = boards the fix alone can make clean (here 0);
- upper bound of mean T2 = sum of (1 - T2) over the boards with surviving placement errors / n, and say it has no measured cause;
- count the reference DRC errors of each board classed PLACER-MADE (2 of 5 had one) and say what I did not recount;
- name what the scorer does not see as a question for the Referee (P0 reads only courtyards, outline, keep-outs; T1 needs 2 nets on a netless item), and whether a launch waits for it (same released check on both sides: no).

**Why:** a fixed consequence taken without its reach led to a version with no room before (see [[plan-screen-before-version-and-nontarget-reach]]).
**How to apply:** at any REVIEW whose word orders a version; put the reach in the History line and the Next line for the PLAN.

**Shell.** `echo =====` fails in zsh (=cmd expansion); `for` loops, awk programs and rg with a shell glob argument stop for approval: use a look.py and `rg -g`. Line edits of the multi-KB STATUS and ledger lines: one apply.py with every anchor asserted to match once, replaced lines appended to comms/reviews/ first.
