# Re-bar of router v37 on dev-v2 (e11): e10 runs 1-3 + run 4 stopped at 20 of 56 rows

Stopped by the amended stop rule (lead, 2026-10-22 18:40) after v40 read line_gain yes. A board without a run-4 row keeps its 3-run status.

Bar = boards clean in every run that has their row: 42 of 56 (small/medium/large 25/10/7). Flippers (3): pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4, pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc, pcbench__wavegen_waveform-generator.

line_gain (v40 vs this bar): yes: program.md gain rule (Plateau and pivot rules), 3 candidate runs against the bar (e10 r1-r3 + run 4's first 20 rows, amended stop rule), flippers count nothing: 1 more large board clean in every run, with no board lost, no T0/T1 added, mean T2 within 0.005; clean in every run 45 vs 42 (gained 1, large 1; flippers clean in every candidate run 2, not counted), lost 0, T0/T1 added 0, mean T2 +0.000259; mean T2 change vs the 3 complete runs +0.000301 (ok)

| board | band | clean runs |
|---|---|---|
| pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 | large | 3/4 |
| pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc | small | 1/3 |
| pcbench__wavegen_waveform-generator | medium | 2/3 |

Clean in none: 11. Full table in the .json.
Confirm report: scoreboard/reports/e11-rebar-confirm-dev-v2-v40.md
