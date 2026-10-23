---
name: review-milestone-missed-in-protected-budget
description: REVIEW when a protected line's milestone step ends missed (nothing registered) — History MISSED line, plain blockers in Now, next step = harness gap first; recompute the builder's share from its rows
metadata:
  type: feedback
---
A milestone missed inside a protected budget (bundle core M1 at step 4, 2026-10-23) parks nothing: count the step,
History line "M1 MISSED at step N, parks nothing", ledger Notes = the blockers, STATUS Now = blockers in plain words
(boards lost, boards not run), Risks = steps the miss takes from the next milestone; queued lines gated on it stay queued.

**Why:** program.md 1e: a miss is reported with what blocked it; park only after step 12 with neither M2 nor M3.
The builder's 10-board share line (183/241) disagreed with its own rows (197/242): runs at mixed budgets (300 vs 600 s).

**How to apply:** sum the table rows yourself; flag mixed budgets (dev-v2 scores at 600 s). If the Referee's kit step
found a harness gap (core's input lookup under eval.run_suite reads <board>/s0/), put that fix FIRST in the next step's
Next line, before more board runs. See [[review-milestone-trivially-met-by-fallback-add-coverage-share]].
