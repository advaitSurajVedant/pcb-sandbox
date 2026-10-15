# e9 table, dev-v2-rs (clean boards per size band; small/medium/large = 26/13/17 boards)

| run | clean small | clean medium | clean large | clean | mean T2 | mean T2 uncensored | counted errors | T3_all | censored | T2 none | cap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| fr-keepout@v21-e9-r1 | 20 | 6 | 6 | 32 of 56 | 0.9508 | 0.9508 | 106 | 3567 | 0 | 0 | 0 |
| fr-keepout@v23-e9-r1 | 21 | 8 | 6 | 35 of 56 | 0.9698 | 0.9698 | 63 | 3524 | 0 | 0 | 0 |
| fr-keepout@v25-e9-r1 | 23 | 8 | 6 | 37 of 56 | 0.9577 | 0.9577 | 65 | 3526 | 0 | 0 | 0 |

Layout numbers on the clean boards (means; beside the clean count, never a tier):

| run | n | side_by_side | wasted_mm2 | via_spots | area_per_join_mm2 |
|---|---|---|---|---|---|
| fr-keepout@v21-e9-r1 | 32 | 0.0469 | 20.6027 | 10.3125 | 11.0220 |
| fr-keepout@v23-e9-r1 | 35 | 0.0488 | 23.6103 | 11.4857 | 11.3949 |
| fr-keepout@v25-e9-r1 | 37 | 0.0439 | 19.7151 | 10.5676 | 10.4533 |

Rules: scoreboard/tools/e9_tables.py docstring. Rows sha256 and trees: the .json beside this file.
