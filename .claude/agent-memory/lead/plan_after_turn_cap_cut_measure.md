---
name: plan-after-turn-cap-cut-measure
description: PLAN after a builder [measure] step was cut by the 60-turn cap at minute 9 (new script + test + 18 boards in one step, only a clock stop rule), beside a parked line's gain without promotion - how the bead was resized and which Referee null read was ordered
metadata:
  type: feedback
---

A step that writes a new script and then runs it on N boards needs a CALL budget in the spec, not a clock rule: the
builder's cap is 60 turns and debugging eats them in minutes. Write "test first; boards in a named order, one call
each; a debug allowance of 10 calls; the tables by call 30 with whatever is done; a board not debugged = not done
(PARTIAL), not a failure". See [[plan-reopen-decided-by-overlay-measure]], [[review-gain-without-promotion-frozen-line]].

**Why:** PLAN c20261011-152454's spec for pcb-0rb6 said "at minute 60 write the tables"; the cap came at minute 9,
after about 50 debug calls, with no table and no note (supervisor report: continue, a second cap = split request).
The cut step wrote no table, so it does not count against the bead's steps.

**How to apply:**
- Resize at the next PLAN by rewriting the description, not by a third note: `bd show <id> --json | jq -r
  '.[0].description' > old.txt`, Write head.txt ("NEXT = STEP 2 ... wins over the notes", what exists, the call
  budget) and tail.txt (budget, done when), `head -56 old.txt > mid.txt`, cat the three, `bd update <id> --body-file
  new.txt --title "..." -p 0 --append-notes "..."` (one call). Keep the rule fixed before the data word for word;
  void the optional part (pool boards) instead of carrying it.
- Read the committed script's `__main__` (30 lines) before writing the budget: it tells the flags that exist
  (--board, --all-a --keep) and what is missing (the table writer). Name "the 5 largest reach" boards yourself
  (a 12-line reach.py over conn.tsv and boards.tsv; `python -c` over several lines is refused, Write the file).
- A Referee bead in progress that waits for the human hides `bd ready` work: `bd note <waiting id> "Not this cycle's
  step: <new id> runs alone"`.
- Before ordering a "null read" of the promote comparison, do the arithmetic from published counts: with one row
  per board against a B side of 3 runs, the mean clean-share difference is (A's clean count - B's mean clean
  count) / boards. v21's runs had 16 / 18 / 18 clean, v22 16: the champion's weakest run has v22's mean (-.0238).
  That made the read worth a step: each single champion run through eval.compare.decide, own bar AND leave one
  out, after a control that must reproduce the published verdict, reading fixed as "condition 2 fails in n of 3".
  Label the arithmetic "mine, not a result"; a change of the comparison is an evaluator release (the human's).
- Cost: about $1.5, 22 calls; no ledger edit when no version was scored since the REVIEW (say so in Next).

2nd use (PLAN c20261014-211516, supervisor's split task after a Referee task's second cap at 82/80 and 101/80,
not cut): split the named next step (2b -> 2b-i, 2b-ii) AND put "checkpoint note at ~50 calls, stop by ~65, carry
the rest" in every remaining step of the series (other task's big step too, with its natural cut named), then
recount the series budget and fix every human-facing "in about N steps" line in STATUS in the same edit.
