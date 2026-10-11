---
name: review-gate-run-and-search-table
description: REVIEW of a place-v1 gate run under p1 and of a builder search table; recount recipe, and the check that found a search value the scorer's routing did not repeat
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
