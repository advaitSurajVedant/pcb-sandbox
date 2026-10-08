task: pcb-oke  status: CLOSED, v14 shipped (informational numbers; Referee must score).
Cause: xy-limit has 4 Edge.Cuts holes. KiCad's DSN export makes them all-layer keepouts with no margin. Freerouting keeps only the DSN clearance (0.2) from them, but the project edge clearance is 0.5. Result: copper_edge_clearance error, legalize deleted the 22.5 mm Y_SIG track, and the reroute pass could not restore it.
Fix: keepout.inflate_edge_keepouts, called after clamp_dsn in __main__.py and reroute.py. It grows convex all-layer keepouts by (min_copper_edge_clearance - DSN clearance). board_minima now also reads min_copper_edge_clearance. Spec version is 14.
Rows: xy-limit T2 .875 -> 1.0. bms-c1, pi-interface, view_screen, synth-L0-1, synth-L1-1 and synth-L2-1 have T0 ok, T1 0 and T2 unchanged from v13.
Files: registry/runs/2026-10-08-builder-xy-limit-01.json, runs/builder/xy-limit-v14/, tests/test_edge_keepout.py, scripts/xy_prelegal.py.
Next: Referee scores v14 on dev. The board outline itself is not grown (not seen failing). pcb-r9e and pcb-0s5 are still open.
Note: runs/eval/fr-keepout/dev/results.jsonl was overwritten by my single-board runs. The v13 dev rows are in scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v13.md, so the Referee should re-score the whole suite.
