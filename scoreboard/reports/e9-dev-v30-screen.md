# SCREEN: fr-keepout@v30 (fr-keepout@v30-e9-r1) vs the line's best fr-keepout@v25 (dev-v2-rs, e9; one run against 3)

In short: Router v30 (v25 plus a rip-up stage and legal grid-fallback paths) routed the 56-board routing suite once
under the clean rule (evaluator e9, 300 s a board). It made 40 boards clean. The bar is the line's best, v25, which
has 35 boards clean in all three of its runs. v30 keeps all 35, adds 5 (3 that v25 never made clean in any run:
ThinkerShield and kitspace_flypi, medium; kitspace_RPi_shield, small; and 2 that v25 made clean only sometimes:
cat-trainer, deskbot), adds no integrity failure or short, and its average completion is higher (+0.0043). That
passes the screen. Without the 2 boards v25 sometimes cleans, +3 remains, still above the +2 bar. One run is a
screen only: the gain counts once 2 more v30 runs confirm it (the lead orders that). Nothing is promoted, and the
month's hidden-test runs are used, so no promotion can happen before November. No answer needed.

Word: **SCREEN PASS** (way (a) with guards G).

Inputs: release e9 (job worktree commit 147094a; the e9 tree guard reads ok on it). v30 r1: job
e9-v30-screen-20261015-220856 (router 0c23b5ed, CPUs 8-15,24-31 pinned, exit 0, 4886 s wall / 6647 s CPU, load
2.8 at start, none censored). v25 r1-r3: the published e9 runs (table scoreboard/reports/e9-dev-v25-confirm-table).
Table: scoreboard/reports/e9-dev-v30-screen-table.md/.json (ok, no problems). Word: scoreboard/tools/e9_dev_screen.py
(rules written before any v30 row was read; checked first on v25 r1 against v25's own 3 runs: 37 vs 35, +.00105,
as published) with runs/referee/pcb-3pzo/screen_cfg.json.

| | small | medium | large | clean | mean T2 |
|---|---|---|---|---|---|
| fr-keepout@v25, clean in every run of 3 | 21 | 8 | 6 | 35 of 56 | 0.9566 (mean of 3) |
| fr-keepout@v30 r1 | 24 | 10 | 6 | 40 of 56 | 0.9610 |

Gained (5): pcbench__ThinkerShield_ThinkerShield (medium), pcbench__cat-trainer_teensy_base_pcb (small), pcbench__deskbot_breakout (small), pcbench__kitspace_RPi_shield (small), pcbench__kitspace_flypi (medium).
Lost (0): none.
T0/T1 failures added: none. Mean T2 change: +0.004315 (floor -0.005). Censored: none.

Layout over the 35 boards clean in the candidate's run and in every run of the best (best's value = mean of its 3 runs; better = higher side by side, lower wasted gaps, via spots, area per connection):

| number | n | best | cand |
|---|---|---|---|
| side_by_side | 35 | 0.0463 | 0.0465 |
| wasted_mm2 | 35 | 20.2086 | 20.1041 |
| via_spots | 35 | 11.0762 | 11.1143 |
| area_per_join_mm2 | 35 | 10.5367 | 10.5316 |

Cand better on: side_by_side, wasted_mm2, area_per_join_mm2; best better on: via_spots.

Boards clean in some runs of the best, not all (the candidate's state):

- pcbench__cat-trainer_teensy_base_pcb (small): best clean [True, False, False]; cand clean True, open 0, shorts 0, errors 0
- pcbench__deskbot_breakout (small): best clean [True, True, False]; cand clean True, open 0, shorts 0, errors 0

v23's clean boards (not among v25's):

- pcbench__NRC2016_usb_sio (medium): cand clean False, open 13, shorts 0, errors 5, status ok; best clean per run [False, False, False]
- pcbench__srambo_1_srambo_1 (medium): cand clean False, open 21, shorts 0, errors 12, status ok; best clean per run [False, False, False]
- pcbench__mearm-base-pcb_ServoPCB (small): cand clean False, open 5, shorts 0, errors 0, status ok; best clean per run [False, False, False]

v25's 6 open-only boards (builder targets; v30's builder runs named kitspace_flypi and kitspace_RPi_shield):

- pcbench__mppt-2420-hc_mppt-2420-hc (large): cand clean False, open 1, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__pwm-2420-lus_pwm-2420-lus (large): cand clean False, open 5, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__kitspace_flypi (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__ThinkerShield_ThinkerShield (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc (small): cand clean False, open 1, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__kitspace_RPi_shield (small): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]

line_gain: pending, rule: screen pass: line_gain after 3 runs, vs: fr-keepout@v25

Rules: scoreboard/tools/e9_dev_screen.py docstring. Rows sha256, layout per number, record: the .json beside this file.
