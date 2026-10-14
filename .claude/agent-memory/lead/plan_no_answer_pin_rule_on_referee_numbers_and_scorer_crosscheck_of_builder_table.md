---
name: plan-no-answer-pin-rule-on-referee-numbers-and-scorer-crosscheck-of-builder-table
description: PLAN, second cycle without the human's yes, a builder trial word (FIXED) that "speaks for" moving the pinned router - rule the pin by a pre-fixed rule on Referee numbers, give the waiting Referee step to reading the builder's stored boards with the patched scorer, take the builder's next target from C_raw minus C_1B
metadata:
  type: feedback
---

PLAN c20261013-174018 (pcb-qckl new, pcb-6ewk new and deferred, pcb-n0h7 step 4 as a note). Nothing scored, no answer, eval/VERSION still e7.

- A builder word that "speaks for" a version is not the ruling. The pin (program.md: fr-keepout's frozen version, changes only through a new release) moves only on Referee numbers: fix a PIN RULE before any row of the new release (dev suites first, candidate's 3 runs in the same waves as the champion's floor runs; conditions: no new T0/T1, mean T2 not below the bar by more than the floor, guard suite not worse, fewer width-refused pieces on stored trial boards), say "not a promotion", and make the placement suites' release line and rows wait for the reading.
  **Why:** the trial was one route a side, counted by the builder's own tool; a pin moved after the placement suites ran costs them again (18 h), a pin moved on an unscored version risks every placement row.
  **How to apply:** write the rule verbatim into the note on the release task and the plan record; the scoring bead is created and deferred (`bd defer <id>`) with "candidate = newest registered fix version with the word FIXED; command from the candidate's own commit" (each registration overwrites router/candidates/<line>.json). Ask the Referee to say if the order (dev part first) cannot hold.
- Referee step while the yes is still open, after the dry run of the apply is done: ONE tool, the patched scorer in the kept side copy on the builder's stored routed boards, two forms (with and without the generated files). It gives two words from the same calls: the builder's table AGREE / DIFFER (cause class RULE-FILE FORM, COUNTING, SCORER = defect of the patch), and the confirmation of a sentence I gave the human (default C). Prefer a step that checks numbers my rulings lean on over a P2 cleanup.
- Builder's next target from its own table: C_raw - C_1B per board on the fixed side = connections the leftover thin pieces cost (here 16 of 1063, 11 on one board). State it as the upper bound; order cause table first, then a default-off switch, then routes; the stored side is not routed again.
- Shares while both lines' pending versions wait for a release: order no method step on them, say openly that the exploring share is not served, count no block.
- Shell: a heredoc inside a compound command and `awk` with `$` fields are refused ("Parser skipped input", "multiple operations"): Write a script and run it. After `cd` into another folder the working directory sticks; always `cd /home/advait/pcb-sandbox &&`.
- Cost: about $2.2 with two new specs and one long note; apply.py (asserts, bd create with --json, ids.json for reruns, STATUS, ledger, record) in runs/lead/plan-174018/ is reusable.
- 3rd no-answer PLAN (c20261013-185907, pcb-jnhd + pcb-n0h7 step 5): once the fix version reads FIXED on its own trial boards, both waiting steps TEST THE CANDIDATE, neither builds on it. Referee: the same stored-board tool on the new version's boards, plus a cost word for a fix that edits finished copper (boards where the log's own counter is 0 are the route-to-route control). Builder: a [measure] on boards OUTSIDE the trial set, from the suite the pin rule reads on (dev-v2), sample fixed by a rule before any route (changed class widths, every second by stored seconds under a cap: select.py), word HOLDS / LEAKS / HOLDS-COSTS with the consequence said beforehand.
  **Why:** the rule's wave costs 4.7 routing hours; a leak found there costs it again.
  **How to apply:** recount the builder's table per board first (its handoff's per-board line was a first attempt's); STATUS.md ends with a newline, so split gives 61 items for 60 lines; cost about $2.3.

Related: [[plan-no-answer-dead-background-routes-and-dry-run-of-apply]], [[plan-fix-version-on-frozen-line-beside-pending-series]].
