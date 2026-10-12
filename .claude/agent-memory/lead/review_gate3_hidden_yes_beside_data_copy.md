---
name: review-gate3-hidden-yes-beside-data-copy
description: REVIEW where the hidden test's yes passes a line's gate 3 beside a builder data-copy step; what the lead can witness, how W is set at gate 3, and command forms that wasted money
metadata:
  type: feedback
---

A hidden-test yes at gate 3 is recorded in the ledger at the REVIEW (History line "GATE", status cell, since-gain cell
switches from "gate N of M" to "k of W steps"); promotion and the order of the month's remaining runs stay with the PLAN.

**Why:** the Referee's report says "gate 3 is applied by the lead", and the rule is mechanical (program.md lines 121, 152:
Gain against the champion, then yes to "better"). The REVIEW of 2026-10-11 (c20261011-183216, placement-v4) did it in
one apply.py run.

**How to apply:**
- W at gate 3 comes from the line's whole record: p = (gains + 1) / (counted steps + 4); with 1 gain in 11 steps the
  formula gives 21 and the cap keeps 15. "Since gain" counts every counted step after the gain, no-version steps too.
- The lead cannot call the hidden-test tool. Witnesses I can have: the bead note "HIDDEN TEST ANSWERED", `git diff
  <step before> <step> -- <report>` piped to `rg '^[+-]'` (only the hidden_test keys may change, no number), `git diff
  --stat` on eval/, router/, scoreboard/champions.json (empty), the report's tests through tools/q. Say in STATUS that
  the answer itself is not checked by me.
- Write beside the yes what it does not tell: the grid's P0 failures score T2 = 0 (8 of 34 on place-v1), board count in
  the verdict (18, against estimates of 9 and 40), and any load burst inside the run's unknown end window.
- Data-copy recount: own sha256 of source, copy and sums line (check.py, 180 of 180), ids against the candidates file,
  the first set's sums. Count board folders by id: data/boards/placement holds a hidden .claude folder (72 dirs for 71
  boards).
- Money lost this time: `cat` of a builder witness.json (5k tokens; use cut -c or jq length first); `echo =====` as a
  separator fails in zsh (use "#-#-#"); a python heredoc with quotes and braces is refused (Write the script).
- No promote comparison exists for a placement version yet: the e7 report holds line_gain only (see
  [[plan-gate3-hidden-test-beside-builder-routing]], [[hidden-test-planning]]).
