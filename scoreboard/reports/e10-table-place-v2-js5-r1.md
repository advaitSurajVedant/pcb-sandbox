# e10 table, place-v2-rs2 (clean boards per size band; small/medium/large = 12/18/5 boards)

| run | clean small | clean medium | clean large | clean | T0 fails | T1 boards | mean T2 | mean T2 uncensored | counted errors | T3_all | censored | T2 none | cap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| joint-search-v5-place-v2-rs2-e10-pin34-r1 | 11 | 7 | 1 | 19 of 35 | 0 | 1 | 0.9490 | 0.9490 | 35 | 35 | 0 | 0 | 0 |

Mean T2 per band: joint-search-v5-place-v2-rs2-e10-pin34-r1 small 0.9949, medium 0.9573, large 0.8088

joint-search-v5-place-v2-rs2-e10-pin34-r1: boards clean in all 3 e9 runs (21) but not clean here: 2

- avr_frs_shield_avr_frs: status None, T0 True, T1 0, T2 0.8871, opens 7, counted errors 0 (none), runtime 253.4 s
- iCE40-IO_ICE40-IO_Rev_A: status None, T0 True, T1 0, T2 0.9815, opens 3, counted errors 0 (none), runtime 211.0 s

Clean here, not clean in every e9 run: 0: none

Layout numbers on the clean boards (means; beside the clean count, never a tier):

| run | n | side_by_side | wasted_mm2 | via_spots | area_per_join_mm2 |
|---|---|---|---|---|---|
| joint-search-v5-place-v2-rs2-e10-pin34-r1 | 19 | 0.0483 | 15.5131 | 10.8421 | 7.5268 |

Rules: scoreboard/tools/e10_tables.py docstring. Rows sha256 and trees: the .json beside this file.
