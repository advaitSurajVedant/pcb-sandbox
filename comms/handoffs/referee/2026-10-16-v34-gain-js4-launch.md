# Referee handoff 2026-10-16 08:51 (cycle 20261016-083549-c1)

## Done
- pcb-p9r8 CLOSED: v34 confirm job e9-v34-confirm-20261016-060843 ended exit 0 (r2, r3: 56 rows each, censored
  none, cap-flagged none). Table scoreboard/reports/e9-dev-v34-confirm-table.md/.json ok (clean per run v34 44/44/43,
  v30 40/39/39). Verdict (e9_dev_gain.py, frozen; gain_cfg.json written before launch):
  **line_gain YES** vs fr-keepout@v30, way (a): clean in every run 43 vs 37 (+6), lost 0, T0/T1 added 0, mean T2
  .980091 vs .961033 (+.019058). Gained, never clean on v30: 4_digit_hex_display, NRC2016_usb_sio, srambo_1 (medium);
  v30 2-of-3 flips now 3 of 3: ThinkerShield (medium), cat-trainer, deskbot (small). Large 6 = 6. mearm-base 2 of 3
  (r3 one track_dangling); hm-mod-rpi-rtc open 1 in all 3. Report scoreboard/reports/e9-dev-v34-confirm.md/.json
  (In short + Inputs by hand). Hidden test due November (October 4 of 4 used); nothing promoted.
- pcb-0frl CLAIMED and LAUNCHED: job e9-js4-screen-20261016-084954 (joint-search@v4, placer commit f51787f3, job
  commit 0bf541e6; gate ok: e9_tree_rule HEAD ok, eval/ router/ scoreboard/tools clean, run folder absent; load 0.95).
  About 1 h (like e9-u99l-js3).

## Next
1. Poll `tools/gpu-run --status e9-js4-screen-20261016-084954`; while running, poll only.
2. On exit 0: `uv run python scoreboard/tools/e9_tables.py place-v2-rs scoreboard/reports/e9-screen-joint-search-v4-table
   runs/eval/joint-search-v4-place-v2-rs-e9-r1/place-v2-rs::0bf541e6 runs/eval/placement-v4-place-v2-rs-e9-r1/place-v2-rs::7b1df7f2`
3. `uv run python scoreboard/tools/e9_screen.py scoreboard/reports/e9-screen-joint-search-v4-table.json
   scoreboard/reports/e9-screen-joint-search-v4 placement-v4-place-v2-rs-e9-r1 joint-search-v4-place-v2-rs-e9-r1`
   (args checked: table json, stem, best run, candidate run); In short + Inputs by hand;
   append `joint-search@v4 f51787f3` to scoreboard/evaluated.txt; close pcb-0frl with clean per band both sides,
   gained/lost, T0/T1, mean T2, the 4 layout numbers.

## Open
- v34 is the router line's best now by the gain rule (the lead records it); its hidden test waits for November.
