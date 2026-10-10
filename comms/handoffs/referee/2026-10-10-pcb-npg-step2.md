task: pcb-npg [measure] e6 noise floor and bar of fr-keepout@v21 (step 2 of 3: noise floors)     status: step 2 done, bead stays in progress for step 3
did:
- Built the e6 noise floors from the 6 stored A/A runs (runs/eval/fr-keepout@v21-e6-aa1 to -aa3, dev-v2 and dev;
  job e6-aa-j1-20261010-094152). Nothing routed, nothing re-scored, no hidden-test run, champions.json untouched.
- New generator scoreboard/tools/noise_e6.py: the arithmetic is noise_e5.py unchanged (loaded as a private copy
  under the e6 names; formula fixed before the rows were read). It adds: each run checked against the evaluator's
  own rules (eval/compare.aggregate = stored summary aggregate; board_value = each board's T2 and clean), error
  rows and T0 failures with their message, per board wall_s / cpu_s / start / end from cpu.json, and what ran
  beside each run with the boards that ran in those minutes.
- Tests scoreboard/tests/test_noise_e6.py (6 on fixtures, 2 on the published files).
results (Referee measurement; no verdict on any version):
- dev-v2 real (56 boards): SE 0.002058, 2.5 x SE = floor 0.005145 (e5 with v16: 0.005). Run means T2 0.952366 /
  0.949653 / 0.950863 (mean of the 3: 0.950961); clean 15 / 17 / 17; 14 noisy boards, 3 clean flips.
  Cross-check SE from the run means: 0.001922.
- dev-v1 real (7): no board moved, floor 0.005, mean T2 0.982871, clean 6 of 7. Synthetic (90): no board moved,
  floor 0.005, mean T2 1.0, clean 90 of 90.
- Error rows 0, T0 failures 0, shorts 0, censored 0, rows at or over 300 s 0, canary gate 120 of 120: step 3 is
  not held back.
- NRC2016_usb_sio carries 42 percent of the dev-v2 variance (0.9036 / 0.8072 / 0.8193); it ran in no beside
  window. Without its spread the SE would be 0.001574 (floor would be the 0.005 minimum).
- Beside aa1's routing window (10:08 to 10:41:41, 25 dev-v2 boards): run 1 alone differs on 3 boards, run 2 on 1,
  run 3 on 3 of the same 25; mean T2 over them 0.949600 / 0.947160 / 0.950240; wall 2168 / 2212 / 2164 s, CPU
  3075 / 3078 / 3037 s. Run 1 does not stand apart; no number changed.
- DRC cap: 13 dev-v2 boards have a capped type (same in every run); none is unconnected, short, clearance or
  crossing; solder_mask_bridge is capped on 2 boards, where T3 is a lower bound.
files: scoreboard/noise/e6-dev-v2.json, scoreboard/noise/e6-dev-v1.json,
  scoreboard/reports/2026-10-10-e6-noise-floor.md, scoreboard/tools/noise_e6.py, scoreboard/tests/test_noise_e6.py
commands that worked:
- python3 runs/referee/pin.py uv run python scoreboard/tools/noise_e6.py --check     (then without --check)
- python3 runs/referee/pin.py tools/q uv run pytest -q scoreboard/tests              (exit 0)
- python3 tools/pb.py used publish-noise-floor-and-bar ok
dead ends: none.
not checked: the cause of the load.tsv line of 13:50:53 (CPUs 11 and 27); the builder's start time "about 10:08"
  (taken from the notes); why NRC2016_usb_sio is 0.09 higher in run 1 (no router log read). E0 is still open: 0 of
  459 board folders keep a KiCad DRC JSON (pcb-eur).
next: step 3 when the PLAN orders it: champion rows (rows_e5.py is hard-wired to e5: same private-copy pattern or
  a copy), put the noise file's group means into its EXPECTED (dev-v2 real 0.95096, dev-v1 real 0.98287,
  synthetic 1.0), the e6 reference by scoreboard/tools/tiers_rescore.py --run (one board first), champions.json at
  e6 naming v21, the 5-decimal check, the short report. KiCad DRC there is pinned to CPUs 8-15,24-31 while
  joint-search-v1's job is live, with start and end noted on pcb-axx.
