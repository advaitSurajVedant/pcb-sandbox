---
name: plan-time-left-uses-harness-wall-not-router-budget
description: A "time left before the cap" table must use the suite manifest's budget.wall_s_per_board (dev-v2-rs2 = 600 s), not the router's own budget_s (v40 = 560 s)
metadata:
  type: feedback
---

When a step measures how much time a finisher or post-stage has left, the cap is the harness wall per board
(eval/suites/rs/dev-v2-rs2/dev-v2-rs2.json budget.wall_s_per_board = 600; eval/suites/dev-v2.json says 300 but the
scored suite is rs2), minus ~10 s margin. Router v40's budget_s (560) is its internal stop, not the limit.

**Why:** E066 step 1 (pcb-fyj3, 2026-10-24) built its table on 560 s and called 5 boards "no time left" (-0.2 to -27 s)
that actually had 13-40 s; every other board was undercounted by 40 s. It nearly decided the experiment's stop.

**How to apply:** In a spec asking for time left, write the formula and the manifest path in the bead. In review,
check the "cap" column against the manifest before ruling "no time". Related: [[plan-core-handoff-loss-prehandoff-reachability-yield]].
