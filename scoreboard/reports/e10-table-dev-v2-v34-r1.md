# e10 table, dev-v2-rs2 (clean boards per size band; small/medium/large = 26/13/17 boards)

| run | clean small | clean medium | clean large | clean | T0 fails | T1 boards | mean T2 | mean T2 uncensored | counted errors | T3_all | censored | T2 none | cap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fr-keepout@v34-e10-r1 | 25 | 10 | 7 | 42 of 56 | 0 | 0 | 0.9831 | 0.9831 | 29 | 3490 | 0 | 0 | 0 |

Mean T2 per band: fr-keepout@v34-e10-r1 small 0.9992, medium 0.9967, large 0.9480

fr-keepout@v34-e10-r1: boards clean in all 3 e9 runs (43) but not clean here: 3

- pcbench__nunchuk_rf_hw_NunchukRF_V3: status ok, T0 True, T1 0, T2 0.9810, opens 2, counted errors 0 (none), runtime 88.2 s
- pcbench__ponchoeduciaaiot_ponchoeduciaaiot: status ok, T0 True, T1 0, T2 0.9826, opens 2, counted errors 0 (none), runtime 32.1 s
- pcbench__wavegen_waveform-generator: status ok, T0 True, T1 0, T2 0.9932, opens 1, counted errors 0 (none), runtime 63.6 s

Clean here, not clean in every e9 run: 2: pcbench__kitspace_dropbot-front-panel, pcbench__mearm-base-pcb_ServoPCB

Layout numbers on the clean boards (means; beside the clean count, never a tier):

| run | n | side_by_side | wasted_mm2 | via_spots | area_per_join_mm2 |
|---|---|---|---|---|---|
| fr-keepout@v34-e10-r1 | 42 | 0.0453 | 31.2300 | 15.2619 | 11.5489 |

Rules: scoreboard/tools/e10_tables.py docstring. Rows sha256 and trees: the .json beside this file.
