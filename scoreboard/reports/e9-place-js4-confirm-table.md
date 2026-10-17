# e9 table, place-v2-rs (clean boards per size band; small/medium/large = 12/18/5 boards)

| run | clean small | clean medium | clean large | clean | mean T2 | mean T2 uncensored | counted errors | T3_all | censored | T2 none | cap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint-search-v4-place-v2-rs-e9-r1 | 9 | 6 | 1 | 16 of 35 | 0.9294 | 0.9294 | 94 | 94 | 0 | 0 | 0 |
| joint-search-v4-place-v2-rs-e9-r2 | 9 | 6 | 1 | 16 of 35 | 0.9255 | 0.9255 | 90 | 90 | 0 | 0 | 0 |
| joint-search-v4-place-v2-rs-e9-r3 | 9 | 6 | 1 | 16 of 35 | 0.9308 | 0.9308 | 88 | 88 | 0 | 0 | 0 |
| placement-v4-place-v2-rs-e9-r1 | 9 | 3 | 1 | 13 of 35 | 0.9190 | 0.9190 | 126 | 126 | 0 | 0 | 0 |

Layout numbers on the clean boards (means; beside the clean count, never a tier):

| run | n | side_by_side | wasted_mm2 | via_spots | area_per_join_mm2 |
|---|---|---|---|---|---|
| joint-search-v4-place-v2-rs-e9-r1 | 16 | 0.0537 | 15.6832 | 7.8750 | 7.8066 |
| joint-search-v4-place-v2-rs-e9-r2 | 16 | 0.0537 | 15.6832 | 7.8750 | 7.8067 |
| joint-search-v4-place-v2-rs-e9-r3 | 16 | 0.0537 | 15.6832 | 7.8750 | 7.8066 |
| placement-v4-place-v2-rs-e9-r1 | 13 | 0.0562 | 16.1808 | 6.4615 | 8.4451 |

Rules: scoreboard/tools/e9_tables.py docstring. Rows sha256 and trees: the .json beside this file.
