---
name: plan-post-route-stage-budget-frozen-go-local
description: A learned stage after v40 that re-routes the whole board can't fit the frozen per-board budget (E233 60/40 split, via-cause 62->113); follow-on = local finisher with a rip window (E242), not "spare time"
metadata:
  type: project
---
A second full route after Router v40 does not fit the time plan: each board's budget is frozen with its suite (program.md
Goal contract, Time per board) and v40 already uses nearly all of it (Aleste 20 s left; 9 of 10 unclean boards). E233
cut v40 to 60% so the stage could re-route in 40%: no gain, via-cause opens 62 -> 113, PSLab 28 -> 67. "Stage only on
time v40 leaves" fits 1 of 10 boards.

**Why:** offline wins of a learned stage (E228 PSLab 27->12 at FULL budget) assume a second full route; under the frozen
budget that halves the first route.

**How to apply:** for any post-route stage, spec it LOCAL (keep v40's copper, rip a window around each target, route only
those nets; minutes, <= 10% of budget) and test offline on v40's saved routed boards with plain arms (random, none).
Read the 0.40-similar lesson exp new prints: E084's fully locked finisher closed 7 of 207, so lock-all is a known loss;
rip a window. Only lever for more time: the Referee may raise the rule once to 6 s/connection (8.2 approval) if boards end
at the ceiling with free paths. Related: [[plan-time-exp-stage-after-router-premise-false]].
