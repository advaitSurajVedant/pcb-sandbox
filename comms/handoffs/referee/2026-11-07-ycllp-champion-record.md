# Handoff: pcb-ycllp (champions.json dev-v2-rs2 stays fr-keepout@v40)
- scoreboard/champions.json holds no e14 block and no v57/v63 entry (rg v57|v63|e14 finds nothing). v40 (e11, provisional, since 10-22) is the only recorded dev-v2-rs2 champion.
- v63 was never promoted: E380 verdict is gain on the bug-fix check (no board lost, Aleste opens 34 vs 43, side-by-side 21.5k mm), but clean boards were 46/46/46 = v57 46/46/46, so no line_gain on clean boards. The provisional-champion rule promotes only a confirmed line_gain (plus hidden test --need not-worse). Nothing met it, so I did not write champions.json.
- STATUS's "router v63" is a working control (v57 was the earlier one, E327), not a recorded champion. lab.py brief takes the champions.json entry, so WHERE IT FAILS still shows v40.
- Fix, if the owner wants the brief on v63: a decision to promote v63 (or re-bar at e14) by the lead; then I write the e14 block. Autopsies exist at runs/autopsy/fr-keepout@v63-e14-c1..c3.
- pcb-b9osd (v64) stays in_progress; job e14-v64-r123-20261107-113733 running.
