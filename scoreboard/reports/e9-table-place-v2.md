# e9 table, place-v2-rs (clean boards per size band; small/medium/large = 12/18/5 boards)

| run | clean small | clean medium | clean large | clean | mean T2 | mean T2 uncensored | counted errors | T3_all | censored | T2 none | cap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| grid-place-v2-rs-e9-r1 | 1 | 1 | 0 | 2 of 35 | 0.5920 | 0.5920 | 145 | 145 | 0 | 0 | 0 |
| placement-v4-place-v2-rs-e9-r1 | 9 | 3 | 1 | 13 of 35 | 0.9190 | 0.9190 | 126 | 126 | 0 | 0 | 0 |
| joint-search-v2-place-v2-rs-e9-r1 | 9 | 3 | 1 | 13 of 35 | 0.9209 | 0.9209 | 91 | 91 | 0 | 0 | 0 |

Layout numbers on the clean boards (means; beside the clean count, never a tier):

| run | n | side_by_side | wasted_mm2 | via_spots | area_per_join_mm2 |
|---|---|---|---|---|---|
| grid-place-v2-rs-e9-r1 | 2 | 0.2551 | 52.4892 | 10.5000 | 17.7567 |
| placement-v4-place-v2-rs-e9-r1 | 13 | 0.0562 | 16.1808 | 6.4615 | 8.4451 |
| joint-search-v2-place-v2-rs-e9-r1 | 13 | 0.0562 | 15.7796 | 6.6154 | 8.4402 |

Rules: scoreboard/tools/e9_tables.py docstring. Rows sha256 and trees: the .json beside this file.
