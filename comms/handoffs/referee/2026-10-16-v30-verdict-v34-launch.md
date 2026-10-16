# Referee handoff 2026-10-16 04:24 (cycle 20261016-041406-c1)

## Done
- pcb-w7nj CLOSED: v30 line_gain **YES** vs v25 (dev-v2-rs, e9, 3 runs vs 3; rules in scoreboard/tools/e9_dev_gain.py,
  written before r2/r3). Clean in every run 37 (22/9/6) vs 35 (21/8/6); gained kitspace_flypi (medium) and
  kitspace_RPi_shield (small), both 3 of 3 vs 0 of 3; lost 0; T0/T1 added 0; mean T2 of 3 .961033 vs .956646
  (+.004387). Clean per run v30 40/39/39, v25 37/36/35. Rests on exactly 2 boards (+1 without either = no).
  Did not repeat: ThinkerShield 2/3 (r3: 1 counted error), cat-trainer and deskbot 2/3 (r2: 1 open), hm-mod-rpi-rtc 1/3.
  Reports: scoreboard/reports/e9-dev-v30-confirm.md (In short + Inputs written by hand) /.json, -table.md/.json.
  No promotion: October's hidden runs used.
- v29: `fr-keepout@v29 126ebb4` appended to scoreboard/evaluated.txt (registration commit; the file takes no notes),
  plus scoreboard/reports/fr-keepout-v29-superseded.md (lead ruling REVIEW c20261016-014019, pcb-z1qc).
- pcb-p9r8 (in progress): screen_cfg_v30.json best_mean_T2 = .961033 (published value only); gate ok; job
  e9-v34-screen-20261016-042338 LAUNCHED 04:23 (load 1.2, CPUs 8-15,24-31, ~80 min, ends ~05:45).

## Next
1. Poll `tools/gpu-run --status e9-v34-screen-20261016-042338`. While running: poll only.
2. On exit 0: `uv run python scoreboard/tools/e9_tables.py dev-v2-rs scoreboard/reports/e9-dev-v34-screen-table`
   + the eight run paths written out: runs/eval/fr-keepout@v34-e9-r1/dev-v2-rs, fr-keepout@v25-e9-r1..r3,
   fr-keepout@v30-e9-r1..r3, fr-keepout@v31-e9-r1 (each .../dev-v2-rs; no brace expansion here).
3. `uv run python scoreboard/tools/e9_dev_screen.py runs/referee/pcb-p9r8/screen_cfg_v30.json` = the word (lead
   ruling: the line's best at word time = v30 since this verdict); screen_cfg_v25.json beside, informational.
   Check both cfgs' "table" key matches step 2's stem before running. In short + Inputs by hand.
4. Append `fr-keepout@v34 3d4a87c` to scoreboard/evaluated.txt; bd close pcb-p9r8.

## Open
- The lead records v30 as the line's best (methods.md / STATUS); my report only states the verdict.
- Hidden test: October 4 of 4 used; no promotion before November.
