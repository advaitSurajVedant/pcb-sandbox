# e9 table, place-v2-rs (clean boards per size band; small/medium/large = 12/18/5 boards)

| run | clean small | clean medium | clean large | clean | mean T2 | mean T2 uncensored | counted errors | T3_all | censored | T2 none | cap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| joint-search-v5-place-v2-rs-e9-pin34-r1 | 11 | 9 | 1 | 21 of 35 | 0.9527 | 0.9527 | 25 | 25 | 0 | 0 | 0 |
| joint-search-v5-place-v2-rs-e9-pin34-r2 | 11 | 9 | 1 | 21 of 35 | 0.9539 | 0.9539 | 32 | 32 | 0 | 0 | 0 |
| joint-search-v5-place-v2-rs-e9-pin34-r3 | 11 | 9 | 1 | 21 of 35 | 0.9521 | 0.9521 | 33 | 33 | 0 | 0 | 0 |
| joint-search-v4-place-v2-rs-e9-pin34-r1 | 11 | 7 | 1 | 19 of 35 | 0.9519 | 0.9519 | 43 | 43 | 0 | 0 | 0 |

Layout numbers on the clean boards (means; beside the clean count, never a tier):

| run | n | side_by_side | wasted_mm2 | via_spots | area_per_join_mm2 |
|---|---|---|---|---|---|
| joint-search-v5-place-v2-rs-e9-pin34-r1 | 21 | 0.0562 | 15.9657 | 11.0476 | 7.4631 |
| joint-search-v5-place-v2-rs-e9-pin34-r2 | 21 | 0.0562 | 15.9267 | 11.0476 | 7.4630 |
| joint-search-v5-place-v2-rs-e9-pin34-r3 | 21 | 0.0562 | 15.9614 | 11.0952 | 7.4629 |
| joint-search-v4-place-v2-rs-e9-pin34-r1 | 19 | 0.0501 | 15.0994 | 10.1053 | 7.5624 |

Rules: scoreboard/tools/e9_tables.py docstring. Rows sha256 and trees: the .json beside this file.
