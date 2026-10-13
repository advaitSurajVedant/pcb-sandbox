---
name: review-clause-on-expected-boards-and-null-time-measure
description: REVIEW of a Referee launch step whose reading clause (left for me to overrule) excludes exactly the boards where the gain is expected, beside a routed measure that turned a stored-log estimate into a null
metadata:
  type: feedback
---

REVIEW c20261012-174831 (pcb-h8bb step 1, pcb-e4if). What worked, in the order I would repeat it.

**A reading clause left for me before a verdict (rule 2 strict on flip boards).**
- Before ruling, list the boards the clause touches (scoreboard/noise/e7-dev-v2.json, key `clean_flips`: 3 boards) and
  hold them against the builder's expected boards. Here 2 of 3 were the same (cat-trainer, deskbot). Say that in the
  ruling: silence would look like I had not seen it.
- Rule on the principle, not on the expected sign: the clause was fixed by the Referee before any row, it is stricter,
  and "become clean" needs a before state (the reference has ONE row on a board whose status flips). Kept, not overruled.
- Name what would settle a difference between the two readings (a second reference row on those boards; counts when
  clean in neither of 2 and the new version in both) and WHEN I would order it (only if a decision hangs on the
  label). Do not order a routing step for a label on a frozen line.
- Write in the ruling what I have NOT opened (no row of the pending version, not the trial record).
- Ruling goes to: the bead (inline `bd update <id> --append-notes '...'`, no apostrophes), a note file, STATUS, ledger.
**Why:** the verdict step is one step with no room for a question; a clause that meets the expectation list decides
the label, and the human reads the label.
**How to apply:** any Referee item 0 that says "for the lead to overrule BEFORE the verdict".

**Order of events from file times, not from a note's own words.** The note said "written about 18:50"; the file time
was 18:36:07 and the trial began 18:36:18. `stat -c '%y %n'` on the Referee's folder settles it (runs/ is ignored by
git, so no commit shows it). A step cut by the usage limit appears as two tokens.jsonl rows (limited true, then
retry true) and one commit that holds tokens.jsonl only.

**A routed measure against a stored-log estimate.** "router_s near the budget" on 6 boards gave an estimate of .013
mean T2 for more time; routed at 540 s it was .0016 (8 times less), and 5 of 6 routes still stopped on time. A
time-bound route is not a reach. The measure before the request was the right order: 33 min of routing saved a
request to the human for a scoring mode.
- Recount recipe (one call, under 2 min for 7 boards): my own `eval.metrics.tiers(placed, routed)` on copies in
  $TMPDIR, with the REFEREE's stored placed board (row `tiers.input`) as the input and the builder's stored routed
  board; R300 from rows joined on `sha256.placed`; the log's budget_s and seed; then compare with table.tsv.
**How to apply:** a class read from stored logs that says "more X would help" gets a routed measure on the few
boards first, with the word and my expected range fixed in the spec.

**Specs: never ask for `pgrep java`.** A Bash call cannot see the host's processes (the Referee said so in its
launch note; I knew it for my own sandbox and still wrote it into two specs). Ask for the 1, 5 and 15 minute load
and for every job folder having an exit code. Related: [[env-facts-for-planning]], [[load-beside-verdict-job]].
