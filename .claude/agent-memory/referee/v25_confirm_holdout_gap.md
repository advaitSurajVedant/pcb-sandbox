---
name: v25-confirm-holdout-gap
description: pcb-981x — v25 hidden test ANSWERED YES 10-15 21:17 (209 boards, recorded); promotion waits on the human's clean counts + lead's ruling; October 4 of 4 used
metadata:
  type: project
---
pcb-981x Step B DONE 10-15 (c20261015-141229): v25 line_gain YES vs v21 (every-run clean 35 vs 32, lost 0, T2 +.0059);
report scoreboard/reports/e9-dev-v25-confirm.md/.json; verdict tool runs/referee/pcb-981x/verdict_b.py (reusable shape:
A = clean in every candidate run, B = champion's single run, lost = B - A strict). Flips: cat-trainer, deskbot.
Lesson: aa_runs.py rows sit in the WORKTREE until each run ends (empty runs/eval/<id> is not a failure).

Step C DONE 10-15 21:17 (c20261015-205937-c1): job promote-fr-keepout-v25-20261015-182655 answered YES (209 boards);
recorded hidden_test {decision promote-fr-keepout-v25, need not-worse, answer yes} + hidden_test_note in
e9-dev-v25-confirm.json/.md by runs/referee/pcb-981x/record_hidden.py. October 4 of 4 used.
NEXT: no set_champion until the lead rules with both halves (yes AND the human's reading of v25 vs v21 hidden clean counts
from out.log, or pcb-qbfk applied). On a promote ruling: set_champion.py (single-run only, see playbook-line-cap memory)
then an A/A + noise publish for the new champion (re-run its noisy boards twice; bar = average).

Hidden-test facts: tools/holdout answers on mean_t2 ±0.005 and t0t1 only; h3 eval/holdout.py prints clean counts on
the summary line (display only), which a real run keeps in the private out.log. Bare `tools/holdout --status` only:
in a pipe OR after `date;` it reads "this month 0 of 4" (sandboxed). eval/holdout_place.py reuses holdout.width_form;
test_p1_release pins holdout.py + test_holdout.py blobs; e9_tree_rule passes "e9+h3" trees.
**Why:** v25's promotion is the router line's only confirmed gain; the hidden run is October's last.
**How to apply:** a hidden-only fix is named hN; a request must not write "eval/VERSION" with an eN.
