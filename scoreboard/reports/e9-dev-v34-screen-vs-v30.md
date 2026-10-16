# SCREEN: fr-keepout@v34 (fr-keepout@v34-e9-r1) vs the line's best fr-keepout@v30 (dev-v2-rs, e9; one run against 3)

In short: Router v34 (v30 plus the two switches v31 took from v23: the solder-mask clearance and the grid rule) routed
the 56-board routing suite once under the clean rule (evaluator e9, 300 s a board). It made 44 boards clean (25
small, 13 medium, 6 large), the most of any single run so far, against the line's best, v30, which has 37 boards
clean in all three of its runs. v34 adds 7: 4 that v30 never made clean (4_digit_hex_display, NRC2016_usb_sio,
srambo_1, all medium; mearm-base, small: exactly the boards v31 fixed) and 3 that v30 made clean only in 2 of 3 runs
(ThinkerShield, cat-trainer, deskbot). It loses none of v30's 37 (wavegen, the board v31 lost, is clean), adds no
integrity failure or short, and its average completion is higher (+0.0194). So the screen's rules, written before
the run, give SCREEN PASS. As the lead ruled, v34's 2 more runs started at once as one job (06:08, about 2 h 40 min);
the gain counts only if it holds in all 3 runs, by the rules written before that job started. Nothing is promoted:
October's hidden-test runs are used, so a promotion would wait for November. No answer needed.

Word: decides (lead ruling PLAN c20261016-053629: the line's best at word time = v30). The same run against v25's 3
runs, informational: scoreboard/reports/e9-dev-v34-screen.md (SCREEN PASS, 44 vs 35, +9, lost 0).

Inputs: release e9 (job worktree commit 147094a; the e9 tree guard read ok at launch). v34 r1: job
e9-v34-screen-20261016-042338 (router 3d4a87c3, CPUs 8-15,24-31 pinned, exit 0, 4364 s wall / 5900 s CPU, load 1.2
at start, 2.4 at the end, none censored; record runs/referee/pcb-p9r8/screen-record.json). v30 r1-r3: the published
e9 runs (pcb-3pzo, pcb-w7nj). Table: scoreboard/reports/e9-dev-v34-screen-table.md/.json (ok, no problems; clean v34
44, v30 40/39/39, v25 37/36/35, v31 41). Word: scoreboard/tools/e9_dev_screen.py (frozen) with
runs/referee/pcb-p9r8/screen_cfg_v30.json, written before any v34 row existed; best_mean_T2 .961033 = v30's
published 3-run mean (e9-dev-v30-confirm.json), filled before any v34 row existed. v34 rows sha256 15edc848...
Confirm: job e9-v34-confirm-20261016-060843 (r2, r3; same release, router commit and CPUs); verdict rules
scoreboard/tools/e9_dev_gain.py (frozen) with runs/referee/pcb-p9r8/gain_cfg.json, written before the job started.

Word: **SCREEN PASS** (way (a) with guards G).

| | small | medium | large | clean | mean T2 |
|---|---|---|---|---|---|
| fr-keepout@v30, clean in every run of 3 | 22 | 9 | 6 | 37 of 56 | 0.9610 (mean of 3) |
| fr-keepout@v34 r1 | 25 | 13 | 6 | 44 of 56 | 0.9804 |

Gained (7): pcbench__4_digit_hex_display_4_digit_display (medium), pcbench__NRC2016_usb_sio (medium), pcbench__ThinkerShield_ThinkerShield (medium), pcbench__cat-trainer_teensy_base_pcb (small), pcbench__deskbot_breakout (small), pcbench__mearm-base-pcb_ServoPCB (small), pcbench__srambo_1_srambo_1 (medium).
Lost (0): none.
T0/T1 failures added: none. Mean T2 change: +0.019375 (floor -0.005). Censored: none.

Layout over the 37 boards clean in the candidate's run and in every run of the best (best's value = mean of its 3 runs; better = higher side by side, lower wasted gaps, via spots, area per connection):

| number | n | best | cand |
|---|---|---|---|
| side_by_side | 37 | 0.0504 | 0.0502 |
| wasted_mm2 | 37 | 19.9355 | 20.0267 |
| via_spots | 37 | 11.3514 | 11.2703 |
| area_per_join_mm2 | 37 | 10.3733 | 10.3799 |

Cand better on: via_spots; best better on: side_by_side, wasted_mm2, area_per_join_mm2.

Boards clean in some runs of the best, not all (the candidate's state):

- pcbench__ThinkerShield_ThinkerShield (medium): best clean [True, True, False]; cand clean True, open 0, shorts 0, errors 0
- pcbench__cat-trainer_teensy_base_pcb (small): best clean [True, False, True]; cand clean True, open 0, shorts 0, errors 0
- pcbench__deskbot_breakout (small): best clean [True, False, True]; cand clean True, open 0, shorts 0, errors 0
- pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc (small): best clean [False, True, False]; cand clean False, open 1, shorts 0, errors 0

v34's builder targets (pcb-2gkm: open on v30 r1, clean on v31 r1; fast loop, informational: 4 clean 2/2, hm-mod-rpi-rtc 1/2):

- pcbench__4_digit_hex_display_4_digit_display (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__NRC2016_usb_sio (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc (small): cand clean False, open 1, shorts 0, errors 0, status ok; best clean per run [False, True, False]
- pcbench__mearm-base-pcb_ServoPCB (small): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__srambo_1_srambo_1 (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]

v34's must-not-break (pcb-2gkm: clean on v30 r1; fast loop, informational: all clean 2/2):

- pcbench__ThinkerShield_ThinkerShield (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [True, True, False]
- pcbench__kitspace_RPi_shield (small): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [True, True, True]
- pcbench__kitspace_flypi (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [True, True, True]
- pcbench__wavegen_waveform-generator (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [True, True, True]
- pcbench__bypass_crossmix_bypass_crossmix (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [True, True, True]
- pcbench__prog-cc-100mA_prog-cc-100mA (small): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [True, True, True]

line_gain: pending, rule: screen pass: line_gain after 3 runs, vs: fr-keepout@v30

Rules: scoreboard/tools/e9_dev_screen.py docstring. Rows sha256, layout per number, record: the .json beside this file.
