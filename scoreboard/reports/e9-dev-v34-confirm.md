# line_gain: fr-keepout@v34 vs the line's best fr-keepout@v30 (dev-v2-rs, e9; 3 runs against 3)

In short: Router v34 (v30 plus the mask-clearance and grid-rule switches first tried in v23) has now routed the
56-board routing suite three times under the clean rule (evaluator e9, 300 s a board), to check its screen. It is
clean on 43 boards in all three of its runs; the line's best, v30, is clean on 37 in all three of its runs. v34 keeps
all 37, adds 6, adds no integrity failure or short, and its average completion is higher (+0.019). That is a gain by
the rule (more boards clean in every run, none lost): v34 is now the router line's best on this release and suite.
Of the 6: 3 were never clean in any v30 run (4_digit_hex_display, NRC2016_usb_sio, srambo_1, all medium); 3 were
clean in 2 of 3 v30 runs and are now clean in 3 of 3 (ThinkerShield, medium; cat-trainer and deskbot, small). Without
those 3 it would still be +3, and without any single board +5: the gain does not rest on one board. Large boards: 6
for both, no change. One screen board did not repeat: mearm-base (small), clean in 2 of 3 (run 3: one dangling track
end, no connection open). hm-mod-rpi-rtc stays one connection open in all 3 runs. On the 37 boards both keep clean,
the four layout numbers differ by under 0.5%. Nothing is promoted: promotion needs the hidden test, and October's 4
hidden-test runs are used, so it waits for November. No answer needed.

Inputs: release e9 (job worktree commit 147094a, the release commit recorded for dev-v2-rs); v34 router commit
3d4a87c3 (registration). v34 r1: the screened run (job e9-v34-screen-20261016-042338, 4364 s wall / 5900 s CPU, load
1.2 at start). v34 r2, r3: job e9-v34-confirm-20261016-060843 (CPUs 8-15,24-31 pinned, exit 0, problems none; r2
4395 s wall / 5989 s CPU, load 9.5 at start from outside work, 1.2 at its end; r3 4391 s wall / 5914 s CPU, load 1.2
at start; 56 rows each, none censored, none cap-flagged). v30 r1-r3: the published e9 runs. Table:
scoreboard/reports/e9-dev-v34-confirm-table.md/.json (ok, no problems; clean per run v34 44/44/43, v30 40/39/39).
Verdict: scoreboard/tools/e9_dev_gain.py (frozen, unchanged since pcb-w7nj) with runs/referee/pcb-p9r8/gain_cfg.json
(written 06:10, before r2 and r3 were launched). Mean T2 per run: v34 .980408/.980740/.979124 (mean of 3 .980091),
v30 .960961/.960904/.961234 (.961033). Hidden test: not run (October's 4 used); due November.

Verdict: **yes** (program.md gain rule (Plateau and pivot rules), 3 runs against 3: way (a) more clean boards with guards G; clean in every run 43 vs 37 (+6), lost 0, T0/T1 added 0, mean T2 +0.019058).

| | small | medium | large | clean | mean T2 (mean of 3) |
|---|---|---|---|---|---|
| fr-keepout@v30, clean in every run of 3 | 22 | 9 | 6 | 37 of 56 | 0.9610 |
| fr-keepout@v34, clean in every run of 3 | 24 | 13 | 6 | 43 of 56 | 0.9801 |

Clean per run: fr-keepout@v30 [40, 39, 39], fr-keepout@v34 [44, 44, 43].
Gained (6): pcbench__4_digit_hex_display_4_digit_display (medium), pcbench__NRC2016_usb_sio (medium), pcbench__ThinkerShield_ThinkerShield (medium), pcbench__cat-trainer_teensy_base_pcb (small), pcbench__deskbot_breakout (small), pcbench__srambo_1_srambo_1 (medium).
Lost (0): none.
T0/T1 failures added: none. Mean T2 change: +0.019058 (floor -0.005).

Layout over the 37 boards clean in every run of both (each side = mean of its 3 runs; better = higher side by side, lower wasted gaps, via spots, area per connection):

| number | n | best | cand |
|---|---|---|---|
| side_by_side | 37 | 0.0504 | 0.0503 |
| wasted_mm2 | 37 | 19.9355 | 19.9130 |
| via_spots | 37 | 11.3514 | 11.2973 |
| area_per_join_mm2 | 37 | 10.3733 | 10.3764 |

Cand better on: wasted_mm2, via_spots; best better on: side_by_side, area_per_join_mm2.

Boards the candidate made clean in some runs, not all (per run: clean, open, shorts, errors):

- pcbench__mearm-base-pcb_ServoPCB (small): True, 0, 0, 0; True, 0, 0, 0; False, 0, 0, 1; best clean [False, False, False]

The screen's gained boards, per candidate run (clean, open):

- pcbench__4_digit_hex_display_4_digit_display (medium): True, 0; True, 0; True, 0
- pcbench__NRC2016_usb_sio (medium): True, 0; True, 0; True, 0
- pcbench__ThinkerShield_ThinkerShield (medium): True, 0; True, 0; True, 0
- pcbench__cat-trainer_teensy_base_pcb (small): True, 0; True, 0; True, 0
- pcbench__deskbot_breakout (small): True, 0; True, 0; True, 0
- pcbench__mearm-base-pcb_ServoPCB (small): True, 0; True, 0; False, 0
- pcbench__srambo_1_srambo_1 (medium): True, 0; True, 0; True, 0

v34's builder targets (pcb-2gkm: open on v30 r1, clean on v31 r1):

- pcbench__4_digit_hex_display_4_digit_display (medium): cand clean [True, True, True], open [0, 0, 0]; best clean [False, False, False]
- pcbench__NRC2016_usb_sio (medium): cand clean [True, True, True], open [0, 0, 0]; best clean [False, False, False]
- pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc (small): cand clean [False, False, False], open [1, 1, 1]; best clean [False, True, False]
- pcbench__mearm-base-pcb_ServoPCB (small): cand clean [True, True, False], open [0, 0, 0]; best clean [False, False, False]
- pcbench__srambo_1_srambo_1 (medium): cand clean [True, True, True], open [0, 0, 0]; best clean [False, False, False]

v34's must-not-break (pcb-2gkm: clean on v30 r1):

- pcbench__ThinkerShield_ThinkerShield (medium): cand clean [True, True, True], open [0, 0, 0]; best clean [True, True, False]
- pcbench__kitspace_RPi_shield (small): cand clean [True, True, True], open [0, 0, 0]; best clean [True, True, True]
- pcbench__kitspace_flypi (medium): cand clean [True, True, True], open [0, 0, 0]; best clean [True, True, True]
- pcbench__wavegen_waveform-generator (medium): cand clean [True, True, True], open [0, 0, 0]; best clean [True, True, True]
- pcbench__bypass_crossmix_bypass_crossmix (medium): cand clean [True, True, True], open [0, 0, 0]; best clean [True, True, True]
- pcbench__prog-cc-100mA_prog-cc-100mA (small): cand clean [True, True, True], open [0, 0, 0]; best clean [True, True, True]

v30's flip boards (clean in some v30 runs, not all):

- pcbench__ThinkerShield_ThinkerShield (medium): cand clean [True, True, True], open [0, 0, 0]; best clean [True, True, False]
- pcbench__cat-trainer_teensy_base_pcb (small): cand clean [True, True, True], open [0, 0, 0]; best clean [True, False, True]
- pcbench__deskbot_breakout (small): cand clean [True, True, True], open [0, 0, 0]; best clean [True, False, True]
- pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc (small): cand clean [False, False, False], open [1, 1, 1]; best clean [False, True, False]

line_gain: yes, rule: program.md gain rule (Plateau and pivot rules), 3 runs against 3: way (a) more clean boards with guards G; clean in every run 43 vs 37 (+6), lost 0, T0/T1 added 0, mean T2 +0.019058, vs: fr-keepout@v30 (line's best; e9 dev-v2-rs, 3 runs)

Rules: scoreboard/tools/e9_dev_gain.py docstring. Rows sha256, layout per number, records: the .json beside this file.
