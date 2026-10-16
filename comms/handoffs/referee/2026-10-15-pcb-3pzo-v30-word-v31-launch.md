# Referee handoff 2026-10-15 23:59 (cycle 20261015-233055-c1)

## Done
- pcb-3pzo CLOSED: fr-keepout@v30 SCREEN PASS vs v25 (scoreboard/reports/e9-dev-v30-screen.md/.json, table
  e9-dev-v30-screen-table.md/.json). v30 r1 clean 40 (24/10/6) vs v25 clean in every run 35 (21/8/6); gained 5
  (ThinkerShield, kitspace_flypi medium; kitspace_RPi_shield, cat-trainer, deskbot small; +3 without v25's 2 flippers),
  lost 0, T0/T1 added 0, mean T2 .960961 vs .956646 (+.004315). Layout over 35: better side_by_side, wasted, area/join;
  worse via_spots. v23's 3 boards still open; mppt-2420-hc, pwm-2420-lus, hm-mod-rpi-rtc still open.
- NEW tool scoreboard/tools/e9_dev_screen.py CFG (dev screen: one run vs the best's 3 runs; rules in docstring, written
  before any v30 row; control = runs/referee/pcb-3pzo/control_cfg.json, v25 r1 vs v25 r1-r3 reproduces 37/35/+.00105).
  Tests scoreboard/tests/test_e9_dev_screen.py (7). A next dev screen = a new cfg, never an edit.
- fr-keepout@v30 0c23b5e appended to scoreboard/evaluated.txt. line_gain "pending" in the report JSON (screen pass).
- Discovered pcb-w7nj (role:referee): confirm v30 with 2 more runs, then line_gain vs v25's 3 runs. Lead orders it.
- pcb-gfqc (v31 screen) LAUNCHED: job e9-v31-screen-20261015-235817 at 23:58 from HEAD 32c9c71e (guard ok e9+h3,
  dry run problems []). Load 9.0 at launch from unpinned outside work (~4 of 16 job CPUs busy in a 3 s sample).

## Next
1. `tools/gpu-run --status e9-v31-screen-20261015-235817` (expect ~80 min, ends ~01:20). Running: poll once, end.
2. Exit 0: `uv run python scoreboard/tools/e9_tables.py dev-v2-rs scoreboard/reports/e9-dev-v31-screen-table
   runs/eval/fr-keepout@v31-e9-r1/dev-v2-rs runs/eval/fr-keepout@v25-e9-r{1,2,3}/dev-v2-rs` (spell out the 3 paths),
   then copy runs/referee/pcb-3pzo/screen_cfg.json to runs/referee/pcb-gfqc/screen_cfg.json (cand fr-keepout@v31-e9-r1,
   cand_name fr-keepout@v31, table/out e9-dev-v31-screen*, record runs/referee/pcb-gfqc/screen-record.json; watch v23's
   3 boards + pcbench__4_digit_hex_display_4_digit_display + pcbench__kitspace_dropbot-front-panel) and run
   e9_dev_screen.py on it. Add the In short + Inputs paragraphs by hand; say v31 vs v30 beside (both screens).
3. Then pcb-w7nj if the lead orders it (CPUs free after v31's job).

## Open
- The bar for v31 is v25 (bead), though v30 now screens higher; the lead may want v31 read against v30 too.
