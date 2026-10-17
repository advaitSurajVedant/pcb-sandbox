# Referee handoff 2026-10-16 21:36 (cycle 20261016-212342-c1)

## Done
- pcb-vy4g CLOSED: scoreboard/champions.json suites.place-v2-rs champion joint-search@v4 -> **joint-search@v5**
  (provisional, since 2026-10-16; registered 3361f630; job argv of all 3 runs recorded in champion_command; pin v34
  3d4a87c3 unchanged; grid packing still beside it as confirmed_champion). Numbers copied from
  scoreboard/reports/e9-place-js5-confirm.json (sha ab62cacf): clean 21/21/21, mean T2 .952882.
- Script: runs/referee/pcb-vy4g/write_champion_js5.py (run once; refuses a second run). js-v4's fields moved to
  replaced_provisional (with its pin-v34 row as the bar js-v5 beat). champions.before.json saved beside it.
- Diff checked at JSON level against HEAD: only suites.place-v2-rs changed; top-level decided_by still names js-v4
  (it records the block's creation; the entry's decided_by names pcb-3wlk).
- Tests: scoreboard/ 619 passed, 2 skipped; test_place_pin_spec + test_p1_release + test_rs_e9 31 passed. No eval/ edit.
- registry/pending.txt: no id missing from scoreboard/evaluated.txt.

## Next
1. pcb-r0a6 (js-v7 screen against js-v5) only if joint-search@v7 is registered; bar = js-v5's 3 pin-v34 runs.
2. A champion change calls for A/A noise runs (brief); js-v5 already has 3 runs, flips 0 — ask the lead before
   spending a job on more.

## Open
- Hidden test: October 4 of 4 used; the next placement-path run checks js-v5 against grid packing.
