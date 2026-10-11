---
name: plan-after-missing-review-and-scorer-interface
description: PLAN when the last cycle ended without a REVIEW; read what the scorer takes from a candidate before aiming a method step at a suite (p1 = placement only); closing a measure bead as item 0 of a method bead
metadata:
  type: feedback
---

Three rules from PLAN c20261010-174734 (p1 release commit done, RELEASES line pending).

1. A run can end between the Referee's step and the REVIEW (git log shows "human: logbook updated (run ended)" right
   after the role commits). The next PLAN then reads both role handoffs itself and makes the checks a decision hangs
   on (here: the status string of item 0, `git diff --name-only <release commit> HEAD -- eval/`), answers a
   handoff's "open, for the lead" points in a bd note, and leaves counts and the long Now paragraphs to the next
   REVIEW.
   **Why:** the Referee's step 2 (RELEASES line) froze the text; its four open points had to be answered before it.
   **How to apply:** first command of a PLAN: `git log --format='%h %ci %s' -8`; no lead:REVIEW commit after the
   last role commits = do this.

2. Before naming a method step's aim on a suite, read the scorer's docstring for what it takes from the candidate.
   p1 (eval/e2e.py, eval/place_suite.py): the candidate is a placer-form command INPUT FIXED OUT, cap 300 s
   (PLACER_CAP_S); the scorer P0-checks OUT and routes it ITSELF with the pin. Rip-up and route moves change no
   place-v1 score; only the returned placement counts. PROTOCOL section 11 Limits: p1 has no hidden-test path
   (eval/holdout.py does not import it), so no placement-suite promotion or gate 3 before a later release.
   **Why:** the PLAN before had aimed joint-search-v2 at a route move; 12 lines of e2e.py changed the aim.
   **How to apply:** `Read eval/<scorer>.py limit 40` costs 1k tokens; do it before the bead, and write the
   change of aim with its reason in the ledger row and History (program.md allows it with one line of reasoning).

3. A measure bead whose rest is paperwork (job ended, result file exists) while the builder has a free routing
   window: defer it and make its closing item 0 of the method bead (the only ready builder bead), with the facts I
   read (exit_code file, result json) in the item. Check at the REVIEW that the builder did close it.
   Related: [[gap-between-verdict-jobs]], [[planning-rules]].

Shell, again: `awk` inside a compound command asks for approval (use head | tail | cut -c); a `cd` followed by
relative paths is refused: absolute paths only. Ledger rows: `head -11 | tail -1 | cut -cA-B` in slices of 1200
chars; the notes section printed 11 lines x 1500 chars = 6k tokens, too much: rg -o an anchor instead.
