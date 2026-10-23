# Referee handoff 2026-10-22 18:58 PDT (cycle 20261022-183959-c1): pcb-d5az READ, CLOSED

In short: router version 40 is the new provisional router champion on dev-v2. Version 37 missed the LED-driver
board in its 4th run, so under the lead's amended stop rule version 40 reads as a gain (45 boards clean in every run
against 42) and the re-measuring job was stopped at 18:52, freeing the Referee's job slot.

## What was done
- Pre-ruled reader for the amended rule: runs/referee/pcb-d5az/read_amended.py (hash in frozen_amended.sha256),
  written and controlled BEFORE reading run 4 (control_amended.py: with no run-4 rows the composed bar reproduces the
  stored 3-run verdict field for field).
- Run 4 snapshot: first 20 of 56 rows (runs/referee/pcb-d5az/r4_partial/results.jsonl + board folders, E0).
- Verdict (frozen gain_e11.decide, bars [e10 r1-r3, run 4 rows + r1's rows for boards without a run-4 row]):
  line_gain YES. Bar 42 of 56 (25/10/7); v40 45 (26/11/8); gained mppt-2420-hc (large); lost 0; T0/T1 added 0;
  mean T2 +0.000259 (4 lists), +0.000301 (3 complete runs; both required).
- Why the unread rows could not change it: lost can only shrink; v40 fails T0/T1 on no board in any run, so no
  T0/T1 add is possible; v37 has 9 opens on mppt in each e10 run (needs the pour); mean T2 margin 0.0053.
- Job rebar-v37-20261022-180717 stopped (stop.json). Reports: scoreboard/reports/e11-rebar-dev-v2-v37.{md,json},
  scoreboard/reports/e11-rebar-confirm-dev-v2-v40.{md,json}.
- champions.json suites.dev-v2-rs2 = fr-keepout@v40 provisional (router da9944fc, e11), v21 confirmed beside it,
  v37 under replaced_provisional (write_champion_v40.py; old file in champions.before.json).

## Open
- Hidden test for v40 vs v21: November's first run (October's 4 used). Placement pin move: the lead's (v43 first?).
- pcb-gpui (new): e11 noise file from v40's 3 stored runs + noisy-board re-runs (measuring part needs the lead).
- Worktree runs/wt/e11-v37-rebar left in place (run-4 identity evidence); safe to remove.
- eval/VERSION still e11: pcb-932l's e12 closing parts wait for the bump.
- pending.txt: no unevaluated id. NEXT per lead: v43's screen pcb-3dsf if v43 gets registered; its bar is v40's.
