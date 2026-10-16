# SCREEN: fr-keepout@v31 (fr-keepout@v31-e9-r1) vs the line's best fr-keepout@v25 (dev-v2-rs, e9; one run against 3)

In short: Router v31 (v25 plus two switches taken from v23: the solder-mask clearance and the grid rule) routed the
56-board routing suite once under the clean rule (evaluator e9, 300 s a board). It made 41 boards clean, the most of
any single run so far, against the line's best, v25, which has 35 boards clean in all three of its runs. v31 adds 7
(5 that v25 never made clean: NRC2016_usb_sio, srambo_1, 4_digit_hex_display, medium; mearm-base, hm-mod-rpi-rtc,
small; and 2 that v25 made clean only sometimes: cat-trainer, deskbot), adds no integrity failure or short, and its
average completion is clearly higher (+0.0209). But it loses one board v25 made clean in every run: wavegen (medium;
one of 146 connections left open, the router stopped after 65 s, so not the time cap). The screen's rules, written
before the run, allow no lost board, so this is a SCREEN FAIL: no confirm runs, nothing promoted. Beside it
(informational): v31 and v30 make different boards clean. Of v31's 41 and v30's 40, 36 are shared; 5 are v31's only
(4_digit_hex_display, NRC2016, srambo_1, mearm-base, hm-mod-rpi-rtc) and 4 are v30's only (ThinkerShield,
kitspace_flypi, kitspace_RPi_shield, wavegen). So v30's rip-up stage and v31's two switches look like they fix
different boards. The builder has already built that combination (Router v34); its one screen run follows v30's two
confirm runs, which started at 01:32. No answer needed.

Word: **SCREEN FAIL** (lost 1 of the 35 boards clean in every fr-keepout@v25 run).

Inputs: release e9 (job worktree commit 147094a; the e9 tree guard reads ok on it). v31 r1: job
e9-v31-screen-20261015-235817 (router 47479b6e, CPUs 8-15,24-31 pinned, exit 0, 4501 s wall / 6083 s CPU, load
8.9 at start (outside work drifting onto the job's CPUs; it was 1.5 at the end), none censored). v25 r1-r3: the
published e9 runs. Table: scoreboard/reports/e9-dev-v31-screen-table.md/.json (ok, no problems; clean v31 41, v25
37/36/35). Word: scoreboard/tools/e9_dev_screen.py (frozen; first checked on v25 r1 against v25's own 3 runs) with
runs/referee/pcb-gfqc/screen_cfg.json, written before any v31 row was read. v31 vs v30 beside:
runs/referee/pcb-gfqc/v31_vs_v30.py (informational, no verdict; v31 rows sha256 0e6ef756..., v30 a8ddeb20...).

| | small | medium | large | clean | mean T2 |
|---|---|---|---|---|---|
| fr-keepout@v25, clean in every run of 3 | 21 | 8 | 6 | 35 of 56 | 0.9566 (mean of 3) |
| fr-keepout@v31 r1 | 25 | 10 | 6 | 41 of 56 | 0.9775 |

Gained (7): pcbench__4_digit_hex_display_4_digit_display (medium), pcbench__NRC2016_usb_sio (medium), pcbench__cat-trainer_teensy_base_pcb (small), pcbench__deskbot_breakout (small), pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc (small), pcbench__mearm-base-pcb_ServoPCB (small), pcbench__srambo_1_srambo_1 (medium).
Lost (1): pcbench__wavegen_waveform-generator (medium).
T0/T1 failures added: none. Mean T2 change: +0.020888 (floor -0.005). Censored: none.

Layout over the 34 boards clean in the candidate's run and in every run of the best (best's value = mean of its 3 runs; better = higher side by side, lower wasted gaps, via spots, area per connection):

| number | n | best | cand |
|---|---|---|---|
| side_by_side | 34 | 0.0451 | 0.0451 |
| wasted_mm2 | 34 | 20.0567 | 20.0517 |
| via_spots | 34 | 10.4314 | 10.4412 |
| area_per_join_mm2 | 34 | 10.7315 | 10.7309 |

Cand better on: side_by_side, wasted_mm2, area_per_join_mm2; best better on: via_spots.

Boards clean in some runs of the best, not all (the candidate's state):

- pcbench__cat-trainer_teensy_base_pcb (small): best clean [True, False, False]; cand clean True, open 0, shorts 0, errors 0
- pcbench__deskbot_breakout (small): best clean [True, True, False]; cand clean True, open 0, shorts 0, errors 0

v31's builder targets (pcb-uyax, informational: NRC2016, srambo_1, mearm-base, 4_digit clean 2/2 there; dropbot not clean):

- pcbench__NRC2016_usb_sio (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__srambo_1_srambo_1 (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__mearm-base-pcb_ServoPCB (small): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__4_digit_hex_display_4_digit_display (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__kitspace_dropbot-front-panel (large): cand clean False, open 2, shorts 0, errors 0, status ok; best clean per run [False, False, False]

v25's 6 open-only boards (builder targets):

- pcbench__mppt-2420-hc_mppt-2420-hc (large): cand clean False, open 1, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__pwm-2420-lus_pwm-2420-lus (large): cand clean False, open 5, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__kitspace_flypi (medium): cand clean False, open 1, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__ThinkerShield_ThinkerShield (medium): cand clean False, open 2, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc (small): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__kitspace_RPi_shield (small): cand clean False, open 1, shorts 0, errors 0, status ok; best clean per run [False, False, False]

v30's screen gains (beside: v31 vs v30, both one-run screens):

- pcbench__ThinkerShield_ThinkerShield (medium): cand clean False, open 2, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__kitspace_flypi (medium): cand clean False, open 1, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__kitspace_RPi_shield (small): cand clean False, open 1, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__cat-trainer_teensy_base_pcb (small): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [True, False, False]
- pcbench__deskbot_breakout (small): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [True, True, False]

line_gain: no, rule: screen (one run; program.md Plateau and pivot rules): lost 1 of the 35 boards clean in every fr-keepout@v25 run, vs: fr-keepout@v25 (line's best; e9 dev-v2-rs, 3 runs)

Rules: scoreboard/tools/e9_dev_screen.py docstring. Rows sha256, layout per number, record: the .json beside this file.
