---
name: review-gate-run-and-search-table
description: REVIEW of a place-v1 gate run under p1 and of a builder search table; recount recipe, the check that found a search value the scorer's routing did not repeat, and the REVIEW of a search candidate's own gate run whose line_gain is against a floor bar
metadata:
  type: feedback
---

When a builder table holds both a search's own value for the returned state and a scorer column for the same
board, compare the two per changed board before accepting "R3 yes" or "improved on N boards".

**Why:** REVIEW c20261010-182136 (pcb-bq5 step 1b): on cat-trainer the search's routing of the chosen placement
gave value 0,0,0 and the scorer's routing of the same file (equal sha256) left 1 connection open and 1 dangling
track. Same pin, budget and seed; router.log says seed_inert true. The handoff reported only the scorer column.
A choice among placements from one routing each is a pick among noisy draws; p1 scores a new draw.

**How to apply:**
- Table columns: `state0_value` and the trial values are (shorts, open, errors); the e2e columns are T2/T3/clean.
  A returned value of 0,0,0 beside an e2e T2 below 1 is the case. Then: sha256sum of the search's out file and
  the scorer's placed file, and one jq over both router.log files (`.reroute.rounds`, `.fr_final`, `.budget_s`,
  `.seed_inert`) shows where they part. Name no cause beyond that.
- The builder's e2e row.json is thin (P0_ok, T1, T2, T3 only); detail is in routed_drc.json
  (`.unconnected_items`, `.violations[].type`) beside it.
- State 0 of a search table can be checked against the Referee's rows of the same placement (open =
  `.tiers.detail.unconnected_legal`, T3 = `.tiers.T3_drc_errors`): a cheap repeat witness, say the count.
- Gate recount for a place-v1 run, one jq -s over rows.jsonl: `.scorer`, `.evaluator`, `.P0_ok`,
  `.placer.status`, `.router.status`, `.inner_router`, `.pad_conflicts`, `.t1_kinds.total`, `.load[0]`; the
  suite's ids with `jq -s '(.[0].ids|sort) == (.[1:]|map(.board)|sort)' eval/suites/place-v1.json rows.jsonl`.
- A time rule in a search: read where the margin is subtracted and where it is added again
  (place_search.py:118 and :47 held back 25 + 25 + a 20 s estimate for a step that took .6 s).
- STATUS rewrite that worked in one pass: one Edit first, then ONE part file with one paragraph per line, and
  `sed -n 'A,Bp'` slices of both files appended with `>>` (no braces), wc -l, cp. Related:
  [[review-ledger-surgery]], [[verdict-review-recipe]].

## A search candidate's own gate run (REVIEW c20261011-002824, joint-search-v2, pcb-l40)

The Referee's line_gain was a yes against the suite's floor bar (grid), which the search's state 0 (the registered
placer) clears alone. Record the verdict as given (gains 1), and write beside it, in the row, History, STATUS Now
and Risks, that the search's own worth is comparison B (against its state 0), with B's three answers.

**Why:** A read +.2756, B read +.0033 (under the floor) and 3 clean boards; a reader of "line_gain yes" alone
would credit the search with the placer's level.

**How to apply:**
- Three reads beyond the recount that found what the report did not have, about 5 calls together:
  (1) the last line of each board's place/placer.log in BOTH runs (`.trials[]`: setting, value, route_s;
  `.returned`): which picks repeat. A trial that was skipped has no `value` or `route_s` (status "no time",
  "same placement as ..."): use .get.
  (2) the builder's registration table.tsv row beside the Referee's for every board whose returned setting
  differs: on cat-trainer the builder's run reached a third setting (complete, clean) and the Referee's runs had
  no time for it, because the first two routings ran 93 to 173 s against 57 and 111 s. A search under a wall-time
  cap returns different things at different routing speeds: say so, name no cause.
  (3) sha256.placed of every row against the stored hashes of state 0 = the re-run list, exactly.
- One python file under runs/lead/review-<cycle>/ (Write tool, then `python3 <abs path>`) does the recount of A
  and B from the rows; a heredoc with braces and quotes is refused, and so is a `;` chain of several jq calls
  (one jq per Bash call, sent in parallel).
- Ledger: a whole table row is replaced by `sed -n '1,10p'` + part file + `sed -n '12,25p'` ... + `tail -n +N`
  (History and Notes inserts in the same assembly; check wc -l = old + inserted lines, then cp). The old 11 KB
  cell goes away with a pointer `git show <last commit>:comms/plans/methods.md`. A later fix to the installed
  ledger: Read lines 1 to 6, then Edit on a unique anchor.
- The Best rule after a suite change: the first version scored on the new suite is the line's best there; the
  next version is compared with it, so the floor-bar question does not come back.
- Token report: if the earlier REVIEW of the same calendar day ran it, write "not repeated" and skip it.

## Index line as of 2026-10-11 11:55 (moved here whole to keep MEMORY.md small)
- [REVIEW of a gate run and a search table](review_gate_run_and_search_table.md) — compare the search's own value with the scorer column per changed board (same sha256, two router logs); place-v1 recount jq; margin counted twice in a time rule; STATUS from one part file + sed -n slices; a search candidate's own gate run: line_gain against a floor bar = state 0's level (write comparison B beside it), placer.log trials of both runs, builder table beside Referee rows (time cap decides the pick), python file by Write, whole ledger row by slices
