---
name: plan-name-suite-kind-scorer-path-and-side-share-window
description: PLAN c20261015-113416 - a spec's control re-score must name the scorer path of the suite's kind (routing suite = run_suite.run_one -> metrics.tiers; placement = place_suite.one_board + e2e.score); side share 1 in 4 in blocks of 2 = side block due within 6 active steps
metadata:
  type: feedback
---
Before a spec names how to re-score a stored board, rg the per-board path for that suite kind: dev-v2-rs (routing)
goes through eval/run_suite.py run_one() -> metrics.tiers(src, out, runtime_s, reference); place-v2 goes through
eval/place_suite.one_board with partial(e2e.score, route_fn=stored). I first copied the placement recipe into a
routing spec and had to append a correction note.
**Why:** a fresh builder follows the spec literally; the wrong path costs a step or gives rows that don't match the Referee's.
**How to apply:** `rg -n "^def " eval/run_suite.py eval/place_suite.py` before writing the control line. Side-line share
"at least 1 in 4, blocks of 2+": after a 2-step side block the active line may take up to 6 steps; write that deadline
in the ledger cell ([[plan-share-deadline-in-ledger-beats-bead-addendum]]).
Read the rolling share in one call: `git log --format=%s | grep -E '\]\[(builder|referee)\]' | head -20` (REVIEW
c20261016-093253: last 4 builder subjects = 1 placement + 3 router -> the next builder step must be placement); the
same list gives the measuring share of the last 20.
