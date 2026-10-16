# SCREEN: fr-keepout@v34 (fr-keepout@v34-e9-r1) vs the line's best fr-keepout@v25 (dev-v2-rs, e9; one run against 3)

In short: INFORMATIONAL, beside the deciding word. Since pcb-w7nj's verdict (v30 line_gain yes) the line's best is
v30, and by the lead's ruling (PLAN c20261016-053629) v34's screen word is the one against v30's 3 runs:
scoreboard/reports/e9-dev-v34-screen-vs-v30.md (SCREEN PASS, 44 vs 37). This file is the same run against v25's 3
runs (cfg runs/referee/pcb-p9r8/screen_cfg_v25.json, written before any v34 row existed). No answer needed.

Word: **SCREEN PASS** (way (a) with guards G).

| | small | medium | large | clean | mean T2 |
|---|---|---|---|---|---|
| fr-keepout@v25, clean in every run of 3 | 21 | 8 | 6 | 35 of 56 | 0.9566 (mean of 3) |
| fr-keepout@v34 r1 | 25 | 13 | 6 | 44 of 56 | 0.9804 |

Gained (9): pcbench__4_digit_hex_display_4_digit_display (medium), pcbench__NRC2016_usb_sio (medium), pcbench__ThinkerShield_ThinkerShield (medium), pcbench__cat-trainer_teensy_base_pcb (small), pcbench__deskbot_breakout (small), pcbench__kitspace_RPi_shield (small), pcbench__kitspace_flypi (medium), pcbench__mearm-base-pcb_ServoPCB (small), pcbench__srambo_1_srambo_1 (medium).
Lost (0): none.
T0/T1 failures added: none. Mean T2 change: +0.023762 (floor -0.005). Censored: none.

Layout over the 35 boards clean in the candidate's run and in every run of the best (best's value = mean of its 3 runs; better = higher side by side, lower wasted gaps, via spots, area per connection):

| number | n | best | cand |
|---|---|---|---|
| side_by_side | 35 | 0.0463 | 0.0462 |
| wasted_mm2 | 35 | 20.2086 | 20.2650 |
| via_spots | 35 | 11.0762 | 11.0286 |
| area_per_join_mm2 | 35 | 10.5367 | 10.5395 |

Cand better on: via_spots; best better on: side_by_side, wasted_mm2, area_per_join_mm2.

Boards clean in some runs of the best, not all (the candidate's state):

- pcbench__cat-trainer_teensy_base_pcb (small): best clean [True, False, False]; cand clean True, open 0, shorts 0, errors 0
- pcbench__deskbot_breakout (small): best clean [True, True, False]; cand clean True, open 0, shorts 0, errors 0

v34's builder targets (pcb-2gkm: open on v30 r1, clean on v31 r1; fast loop, informational: 4 clean 2/2, hm-mod-rpi-rtc 1/2):

- pcbench__4_digit_hex_display_4_digit_display (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__NRC2016_usb_sio (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc (small): cand clean False, open 1, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__mearm-base-pcb_ServoPCB (small): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__srambo_1_srambo_1 (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]

v34's must-not-break (pcb-2gkm: clean on v30 r1; fast loop, informational: all clean 2/2):

- pcbench__ThinkerShield_ThinkerShield (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__kitspace_RPi_shield (small): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__kitspace_flypi (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [False, False, False]
- pcbench__wavegen_waveform-generator (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [True, True, True]
- pcbench__bypass_crossmix_bypass_crossmix (medium): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [True, True, True]
- pcbench__prog-cc-100mA_prog-cc-100mA (small): cand clean True, open 0, shorts 0, errors 0, status ok; best clean per run [True, True, True]

line_gain: pending, rule: screen pass: line_gain after 3 runs, vs: fr-keepout@v25

Rules: scoreboard/tools/e9_dev_screen.py docstring. Rows sha256, layout per number, record: the .json beside this file.
