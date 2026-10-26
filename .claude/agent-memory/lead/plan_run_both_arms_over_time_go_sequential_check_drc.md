---
name: plan-run-both-arms-over-time-go-sequential-check-drc
description: E148 "run both, keep better" picked right on 6/6 but blew every board's time and slowed both arms; next = one after the other, plan arm first capped at half; check DRC of the winning arm before counting its opens
metadata:
  type: feedback
---
When a "route both ways, keep the better" version picks right on every board but runs over the time budget and its
arms slow each other (E148: PSLab plan 23 vs Referee v40 63, 120-ch 39 vs 61; Aleste 7565 s of 4956; v40 arm PSLab
136 vs 63), the next step is one arm after the other inside the board's budget: the cheaper/early-stopping arm first
capped at half, the other gets all time left (Freerouting stops on no progress, so time is handed on).
Pre-rule the read before launch: if only big boards (Aleste, karabas) fail because their v40 half got less time,
stop with "two routes don't fit one budget; choose before routing".

**Why:** pre-rules (a) time, (b) contention, (c) one-board-fails all pointed to the same single step, so one
extension covered it; budget also needed +1 for a double-logged step (2 steps in one cycle).
Also: the winning plan arm had 521 in the DRC field vs 8 — illegal copper never counts, so the read must type the DRC
errors and count opens with that copper removed before the bar.

**How to apply:** read e148.json-style per-board keys (opens, DRC) yourself before speccing; check `exp show` step
cycles for double logs; chain code -> launch (after the other builder job ends, one per role) -> read with deps.
Related: [[plan-side-by-side-pick-contention-walltime-prerule]], [[plan-count-double-logged-steps-before-extending]].
