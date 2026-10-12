---
name: review-guard-reading-to-overrule-and-word-outside-my-list
description: REVIEW of a verdict whose word hangs on a rule reading the Referee left for me to overrule (new T0/T1 failure), beside a class table whose largest class was outside my word list
metadata:
  type: feedback
---

REVIEW c20261012-110532 (placement-v4's verdict on place-v2; pcb-koml's word MIXED). About 20 calls, $2.3.

1. A "FOR THE LEAD TO OVERRULE" line is ruled in the same REVIEW, not passed on. What settled it in 3 steps:
   (a) recount the failing rows of BOTH sides per run from the rows (runs/eval/<run>/place-v2/rows.jsonl: `P0_ok`,
   `tiers.T0_integrity_ok`, `tiers.T1_shorts`, `tiers.clean_pass`, `tiers.T2_legal_completion`; a P0-failed row has
   T2 0 and no T1); (b) read program.md's own sentence (line 103: "A NEW T0 or T1 failure is never a gain") and the
   precedent the Referee names; (c) `bd show` the pending version's scoring bead to see which boards it changes
   (placement-v6 changes exactly NavigationThing, the board with the standing short), so the ruling is written for
   the next verdict too.
   **Why:** the Referee said "settle it before placement-v6's verdict"; a ruling left open would have met the next
   verdict with the rows already seen.
   **How to apply:** write the ruling in 4 places in one pass: the STATUS review line, a ledger History line,
   `bd update <id> --append-notes "GUARD RULING ..."` on every open scoring bead it touches (one bd call per Bash
   call), and a plain FOR THE HUMAN line ("No answer needed", what my reading costs, what happens with no answer),
   since program.md is the human's text.

2. The same version scored on a second suite: no new gain in the record and W holds (W changes only at a line's
   opening, a gain, gate 3); by the Best rule the steps without a gain count from 0 on the new suite. The ledger
   cell keeps the old count as "Before it, on place-v1: ...".

3. A class table whose word list I fixed before the data: the largest class (X, 75 percent of the groups) was one my
   words did not cover, so "MIXED = nothing follows" left the main cause without a consequence.
   **Why:** I wrote words only for the causes I expected (R plus G, S) and predicted CLEARANCE-MODEL.
   **How to apply:** every word list gets an OTHER-DOMINANT word ("one class outside the named ones holds the
   threshold") with its own fixed consequence (a new measure of that class). At the REVIEW recount the class of each
   violation row by the spec's rule, not only the builder's group classes (here hole_clearance .25 required against
   .02 used was R by my rule and X in the table), and give the upper bound "every group with any row of the class"
   to show the word holds under every reading.

4. Env: awk with `>=` is refused like jq's (use `cut -c1-150 FILE | cat -n`); csv.DictReader gives None for a short
   row (catch TypeError beside ValueError); an apply.py that asserts every anchor before any write (rep() with
   count == 1, line picked by startswith) edited STATUS and the ledger in one run, 59 lines.

Related: [[verdict-review-recipe]], [[review-class-table-word-one-flip-and-remeasure]], [[review-ledger-surgery]].
