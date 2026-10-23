---
name: plan-never-idle-pick-deterministic-board-untested-probe-form
description: PLAN when the protected line parks at this cycle's read and every other line is parked or gated → Never-idle small fix on the fallback line, aimed at a board unclean the same way in every run, using a probe form a past close did not cover
metadata:
  type: feedback
---
When the main line's protected budget is spent and its park is certain (a lead peek of the landed screen run shows the
milestone out of reach), don't idle the builder until the REVIEW: under Never idle and the owner's stated default, give
the fallback line ONE change aimed at a board that fails identically in every Referee run (a fix there fires in every
run, so the in-every-run gain rule can pass), using a probe form an earlier "no lever" close did not cover (pcb-3b49
closed whole-board pours; shaped pours untested). Pre-create its screen blocked-by the builder task with STEP 0
"nothing registered -> close" and a run-1 stop rule naming the target board.

**Why:** bundle core 2026-10-23 PLAN c20261023-114219-c1: v2 run 1 = 35 of 56, 1 of 17 large fewer opens; search
line gated by the missed M1; placement's pin move blocked on the owner's e12 bump; flipping boards (Horticulture) had
already burned 2 windows because one-run fixes don't survive spread.

**How to apply:** pick by "same opens in all stored runs" first, then by large band (1 large board = a gain). Say in the
ledger it is not a new window (one change, one board, own clause). Related: [[plan-lever-clause-names-probe-form]],
[[review-park-last-active-line-never-idle-to-queued-reopen]].
