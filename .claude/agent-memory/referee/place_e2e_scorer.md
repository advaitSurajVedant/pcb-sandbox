---
name: place-e2e-scorer
description: End-to-end placement scorer (e6 draft) facts that are not in the code - pinned router trees via git archive in the sandbox, the clean-pass ceiling on place-v1, how rows read, grid-packing floor limits, where to pin a foreground check
metadata:
  type: project
---
The end-to-end scorer (eval/e2e.py, eval/place_suite.py, pcb-n03 steps 2a-2b, 2026-10-09) is e6 draft: every number
from it is informational until the human releases e6 with place-v1.

- Pinned router in a foreground (sandboxed) run: `git worktree add` failed in-session until 2026-10-10 midday
  (read-only .git) and worked at 14:52 that day (see [[gpu-run-detached-eval]]): try it first. `git archive` into runs/eval/_trees/ plus `uv run` inside that directory works in the sandbox (uv
  builds the tree's environment from its cache, no network). The router imports eval.*, so a pin is two commits:
  the router's and the evaluator's (e5 line = 55827e7).
- place-v1 clean-pass ceiling: the two Teensy-3.5-Breakout-Boaard references have courtyards_overlap between FIXED
  parts (T3 12 and 17 on the routed reference, 0 pairs with a free part). No placement can be clean there: at most
  33 of 35. pcb-p73 is closed with no scorer change (the ceiling is accepted); the row's t3_kinds
  courtyards_overlap fixed_fixed / with_free split is how to show it.
- References routed by the frozen router (v21 f5d8428, eval cce1b7c, e6; pcb-6wn step 1, 2026-10-10, one run):
  34 of 35 pass (P0, T0, T1 0, T2 1.0); anima_MotorDrive is at 126 of 127 in 2 of 2 runs with the same routed length
  (the router returns early, 50-61 s, no deleted copper): dropped by the rule. MEASURED clean count 22 of 35, far
  under the 33 above: solder_mask_bridge on 8 boards, malformed_courtyard 2, fixed-fixed courtyards 1 (only
  Teensy_35_Breakout_v2 is in the manifest now), track_dangling 1. Input-or-router origin of those kinds is not
  split. The whole run: 7 foreground calls, 10 min of wall time, router 1049 s; the first one-board call builds the
  tree in 10 s. Scripts: runs/referee/p6wn_rows.py (check + classes), p6wn_report.py (report pair; place_report.py
  is a placer's gate report), p6wn_board.py / p6wn_log.py (why one board is below T2 = 1; router.log is ONE JSON
  line: fr_final, job_timeout_s, total_s, fallback.*). runs/eval/human-place-v1-check2a has 2 rows: no v19 baseline.
- Reading a row: P0 fail = T2 0.0 and T0 false, router not run. Router failure or time cap on a P0-pass board =
  T2 None (counted as 0 in mean T2, listed under router_failed / censored), never a pass.
- A run id is tied to its source, commit, command, pin and manifest hash: a change needs a new id.
- P0 is not extended for pads (ADR-0007 amendment 2): a through-hole part under a surface part on the other side
  passes P0 and fails T1. The row's pad_conflicts shows it before routing; t1_kinds says pad_to_pad vs router
  copper. T1 is metrics.count_shorts (net contacts), not a count of shorting_items: break it down by calling
  count_shorts on subsets, never by re-counting violations.
- pad_conflicts reads P0's DRC report, and P0's run forces only courtyards_overlap to error: a project that sets
  clearance or shorting_items to ignore would hide them. Not checked across the suite.
- Grid-packing floor (eval/grid_pack.py): the strict rule (reference order, cursor never goes back) failed my own
  52 x 46 mm fixture (6 of 7; a 21 mm part last in order). A no-fit board is a P0 failure row, so the floor can be
  mostly P0 failures: report the fit rate next to the floor's numbers. Loosening the rule is the lead's call.
  Measured 2026-10-09 (step 2c-1, manifest 22d093f, 35 boards): 25 fit, 10 do not (packer alone, 8 threads, under
  1 min: runs/referee/p0/grid_fit.py; lines in runs/referee/p0/grid_fit_place-v1.jsonl).
- A whole place-v1 placer run in the foreground (placement@v2 + fr-keepout v19, 300 s): 6 batches of at most 6
  boards with --jobs 4 took 17 min of wall time, the longest batch 5 min; router total 1840 s, placer 31 s. The slow
  board is motor-3xdrv8833-hw_ver1 (272 s, T2 0.75), not the two a PLAN named from v1's timings. A last call with
  no --boards scores nothing and rewrites summary.json for the whole suite.
- Before a legality verdict, list the capped DRC types per board (tiers.detail.capped_types): on place-v1 8 boards
  reach kicad-cli's cap, but only on silk_over_copper / silk_overlap (warnings, in none of P0, T1, T3). A capped
  shorting, clearance or courtyard type would be another matter (P0's courtyard report fails closed).
- The gate 1 report (rows table, totals, verdict line, grid fit, cap note) is built by
  runs/referee/place_report.py RUN_ID GRID_FIT.jsonl OUT_STEM MANIFEST_COMMIT; first result: placement@v2 passed
  gate 1 (P0 35/35, T0 and T1 failures 0), report scoreboard/reports/2026-10-09-place-v1-placement-v2-draft.md.

**Why:** step 2c and the hidden-test script reuse this; the ceiling and the fit rate change how the headline must
be reported.
**How to apply:** report the clean-pass rate with its ceiling next to it; rebuild nothing by hand in _trees (tree()
verifies every file on each call). Before pinning a foreground check, read the running job's cpus (its job file
under runs/referee/) and sample both CPU groups with runs/referee/cpu_load.py: a PLAN note named the job's own
cores once (2b), and load there goes into the noise floors. Say any such deviation in the bd note. Related:
[[place-p0-calibration]], [[pcbench-input-errors]], [[gpu-run-detached-eval]], [[bash-permission-check]],
[[kicad-cli-drc-quirks]].
