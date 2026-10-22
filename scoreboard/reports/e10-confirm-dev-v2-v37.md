# line_gain: fr-keepout@v37 vs the line's best fr-keepout@v34 (e10 run 1) (dev-v2-rs2, e10; 3 runs against the bar's 1 run)

In short: router version 37 (the champion, version 34, plus an option that deletes the dead-end wire stubs the
rule check names) ran the 56-board router test set three times under scorer e10. It finished one more large board
cleanly in every run (the 3-band LED driver board, Horticulture_Light_EQ), lost none of the champion's 42 clean
boards, added no broken design and no short, and its average completion fell by less than a thousandth (limit 0.005).
That meets the gain rule, so version 37 is the router line's new best. Each run made 44 boards clean; two boards
(wavegen, medium; hm-mod-rpi-rtc, small) were clean in only some runs and do not count. No run hit the time cap.
Runs took 6623 / 6387 / 6333 s wall and 8707 / 8377 / 8247 s CPU (CPUs 8-15, 24-31). No answer needed.

Verdict: **yes** (program.md gain rule (Plateau and pivot rules), 3 candidate runs against the bar's 1 run: 1 more large board clean in every run, with no board lost, no T0/T1 added, mean T2 within 0.005; clean in every run 43 vs 42 (+1), large +1, lost 0, T0/T1 added 0, mean T2 -0.000844).

| | small | medium | large | clean | mean T2 |
|---|---|---|---|---|---|
| fr-keepout@v34 (e10 run 1) (bar, 1 run) | 25 | 10 | 7 | 42 of 56 | 0.9831 |
| fr-keepout@v37, clean in every run of 3 | 25 | 10 | 8 | 43 of 56 | 0.9822 (mean of 3) |

Clean per candidate run: [44, 44, 44]; mean T2 per run: [0.981923, 0.982213, 0.982502]; change -0.000844 (floor -0.005).
Gained (1): pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4.
Lost (0): none.
T0/T1 failures added: none. Censored (time cap) per candidate run: [0, 0, 0]; cap-flagged DRC reports per run: [0, 0, 0].

Boards clean in some candidate runs, not all (per run: clean, opens, counted errors, status):

- pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc (small): False, 1, 0, ok; False, 1, 0, ok; True, 0, 0, ok; bar clean False
- pcbench__wavegen_waveform-generator (medium): True, 0, 0, ok; True, 0, 0, ok; False, 1, 0, ok; bar clean False

Layout numbers beside (decide nothing), over the 42 boards clean in the bar and in every candidate run (candidate = mean of its 3 runs):

| number | n | bar | cand |
|---|---|---|---|
| side_by_side | 42 | 0.0453 | 0.0453 |
| wasted_mm2 | 42 | 31.2300 | 31.2048 |
| via_spots | 42 | 15.2619 | 15.2857 |
| area_per_join_mm2 | 42 | 11.5489 | 11.5486 |

Runs: bar fr-keepout@v34-e10-r1; cand1 fr-keepout@v37-e10-r1; cand2 fr-keepout@v37-e10-r2; cand3 fr-keepout@v37-e10-r3.

line_gain: yes, rule: program.md gain rule (Plateau and pivot rules), 3 candidate runs against the bar's 1 run: 1 more large board clean in every run, with no board lost, no T0/T1 added, mean T2 within 0.005; clean in every run 43 vs 42 (+1), large +1, lost 0, T0/T1 added 0, mean T2 -0.000844, vs: fr-keepout@v34 (e10 run 1)

Rules: scoreboard/tools/gain_e10.py docstring. Rows sha256, records, per-board facts: the .json beside.
