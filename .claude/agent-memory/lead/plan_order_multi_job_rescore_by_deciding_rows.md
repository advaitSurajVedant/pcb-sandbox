---
name: plan-order-multi-job-rescore-by-deciding-rows
description: PLAN with several Referee re-score jobs under one-job-per-role gpu-run: order them so rows that decide a pending screen come first; per-board rows are not in *-table.json
metadata:
  type: feedback
---
When a Referee task lists several suite jobs (e.g. pin-v34 re-scores of grid packing, placement-v4, js-v4, js-v5),
tools/gpu-run runs one job per role, so they go one per step. Append an order to the bead: first the rows that decide a
pending screen (bar row, then the candidate), table-only rows last; one launch per step, poll + publish + launch next.

**Why:** PLAN c20261016-173116: pcb-it1r listed js-v5's screen job last of 4 (~1.5 h each) -> the placement word
would have waited ~6 h while its side block came due.

**How to apply:** also, scoreboard/reports/e9-*-table.json holds only band totals per run (no per-board rows); a
per-board question goes into the builder bead's PART 1 from runs/eval/<run>/dev-v2-rs, not answered in PLAN
([[plan-turn-budget-raw-rows-go-to-beads]]).
