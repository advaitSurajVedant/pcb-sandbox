# line_gain: fr-keepout@v30 vs the line's best fr-keepout@v25 (dev-v2-rs, e9; 3 runs against 3)

In short: Router v30 (v25 plus a rip-up stage and legal grid-fallback paths) has now routed the 56-board routing
suite three times under the clean rule (evaluator e9, 300 s a board), to check its screen. It is clean on 37 boards
in all three of its runs; the line's best, v25, is clean on 35 in all three of its runs. v30 keeps all 35, adds 2
that v25 never made clean in any run (kitspace_flypi, medium; kitspace_RPi_shield, small; both clean in 3 of 3 v30
runs), adds no integrity failure or short, and its average completion is higher (+0.0044). That is a gain by the
rule (+2 more boards clean in every run): v30 becomes the router line's best on this release and suite. The gain
rests on exactly those 2 boards: without either one it would be +1 and not a gain. Three boards of the screen's 5
did not repeat: ThinkerShield (clean 2 of 3; one rule-check error in run 3), cat-trainer and deskbot (clean 2 of 3,
one connection open in run 2); hm-mod-rpi-rtc was clean in 1 of 3. Nothing is promoted: promotion needs the
hidden test, and the month's hidden-test runs are used, so it waits for November. No answer needed.

Inputs: release e9 (job worktree commit 147094a, the release commit recorded for dev-v2-rs). v30 r1: the screened run
(job e9-v30-screen-20261015-220856, 4886 s wall / 6647 s CPU). v30 r2, r3: job e9-v30-confirm-20261016-013204
(router 0c23b5ed, CPUs 8-15,24-31 pinned, exit 0, problems none; r2 4790 s wall / 6517 s CPU, load 0.9 at start;
r3 4895 s wall / 6701 s CPU, load 2.4 at start; 56 rows each, none censored, none cap-flagged). v25 r1-r3: the
published e9 runs. Table: scoreboard/reports/e9-dev-v30-confirm-table.md/.json (ok, no problems; clean per run v30
40/39/39, v25 37/36/35). Verdict: scoreboard/tools/e9_dev_gain.py (rules written 2026-10-16 00:30, before r2 and r3
were launched; A/A control on v25 against itself first: 35 vs 35, no) with runs/referee/pcb-w7nj/gain_cfg.json.
Mean T2 per run: v30 .960961/.960904/.961234 (mean of 3 .961033), v25 .957696/.955058/.957184 (.956646).

Verdict: **yes** (program.md gain rule (Plateau and pivot rules), 3 runs against 3: way (a) more clean boards with guards G; clean in every run 37 vs 35 (+2), lost 0, T0/T1 added 0, mean T2 +0.004387).

| | small | medium | large | clean | mean T2 (mean of 3) |
|---|---|---|---|---|---|
| fr-keepout@v25, clean in every run of 3 | 21 | 8 | 6 | 35 of 56 | 0.9566 |
| fr-keepout@v30, clean in every run of 3 | 22 | 9 | 6 | 37 of 56 | 0.9610 |

Clean per run: fr-keepout@v25 [37, 36, 35], fr-keepout@v30 [40, 39, 39].
Gained (2): pcbench__kitspace_RPi_shield (small), pcbench__kitspace_flypi (medium).
Lost (0): none.
T0/T1 failures added: none. Mean T2 change: +0.004387 (floor -0.005).

Layout over the 35 boards clean in every run of both (each side = mean of its 3 runs; better = higher side by side, lower wasted gaps, via spots, area per connection):

| number | n | best | cand |
|---|---|---|---|
| side_by_side | 35 | 0.0463 | 0.0465 |
| wasted_mm2 | 35 | 20.2086 | 20.1687 |
| via_spots | 35 | 11.0762 | 11.1143 |
| area_per_join_mm2 | 35 | 10.5367 | 10.5325 |

Cand better on: side_by_side, wasted_mm2, area_per_join_mm2; best better on: via_spots.

Boards the candidate made clean in some runs, not all (per run: clean, open, shorts, errors):

- pcbench__ThinkerShield_ThinkerShield (medium): True, 0, 0, 0; True, 0, 0, 0; False, 0, 0, 1; best clean [False, False, False]
- pcbench__cat-trainer_teensy_base_pcb (small): True, 0, 0, 0; False, 1, 0, 0; True, 0, 0, 0; best clean [True, False, False]
- pcbench__deskbot_breakout (small): True, 0, 0, 0; False, 1, 0, 0; True, 0, 0, 0; best clean [True, True, False]
- pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc (small): False, 1, 0, 0; True, 0, 0, 0; False, 1, 0, 0; best clean [False, False, False]

The screen's gained boards, per candidate run (clean, open):

- pcbench__ThinkerShield_ThinkerShield (medium): True, 0; True, 0; False, 0
- pcbench__cat-trainer_teensy_base_pcb (small): True, 0; False, 1; True, 0
- pcbench__deskbot_breakout (small): True, 0; False, 1; True, 0
- pcbench__kitspace_RPi_shield (small): True, 0; True, 0; True, 0
- pcbench__kitspace_flypi (medium): True, 0; True, 0; True, 0

v23's clean boards (not among v25's):

- pcbench__NRC2016_usb_sio (medium): cand clean [False, False, False], open [13, 11, 11]; best clean [False, False, False]
- pcbench__srambo_1_srambo_1 (medium): cand clean [False, False, False], open [21, 24, 23]; best clean [False, False, False]
- pcbench__mearm-base-pcb_ServoPCB (small): cand clean [False, False, False], open [5, 5, 5]; best clean [False, False, False]

v25's 6 open-only boards (builder targets):

- pcbench__mppt-2420-hc_mppt-2420-hc (large): cand clean [False, False, False], open [1, 1, 1]; best clean [False, False, False]
- pcbench__pwm-2420-lus_pwm-2420-lus (large): cand clean [False, False, False], open [5, 5, 5]; best clean [False, False, False]
- pcbench__kitspace_flypi (medium): cand clean [True, True, True], open [0, 0, 0]; best clean [False, False, False]
- pcbench__ThinkerShield_ThinkerShield (medium): cand clean [True, True, False], open [0, 0, 0]; best clean [False, False, False]
- pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc (small): cand clean [False, True, False], open [1, 0, 1]; best clean [False, False, False]
- pcbench__kitspace_RPi_shield (small): cand clean [True, True, True], open [0, 0, 0]; best clean [False, False, False]

line_gain: yes, rule: program.md gain rule (Plateau and pivot rules), 3 runs against 3: way (a) more clean boards with guards G; clean in every run 37 vs 35 (+2), lost 0, T0/T1 added 0, mean T2 +0.004387, vs: fr-keepout@v25 (line's best; e9 dev-v2-rs, 3 runs)

Rules: scoreboard/tools/e9_dev_gain.py docstring. Rows sha256, layout per number, records: the .json beside this file.
