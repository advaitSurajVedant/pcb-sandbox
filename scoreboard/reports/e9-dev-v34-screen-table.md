# e9 table, dev-v2-rs (clean boards per size band; small/medium/large = 26/13/17 boards)

| run | clean small | clean medium | clean large | clean | mean T2 | mean T2 uncensored | counted errors | T3_all | censored | T2 none | cap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| fr-keepout@v34-e9-r1 | 25 | 13 | 6 | 44 of 56 | 0.9804 | 0.9804 | 32 | 3493 | 0 | 0 | 0 |
| fr-keepout@v25-e9-r1 | 23 | 8 | 6 | 37 of 56 | 0.9577 | 0.9577 | 65 | 3526 | 0 | 0 | 0 |
| fr-keepout@v25-e9-r2 | 22 | 8 | 6 | 36 of 56 | 0.9551 | 0.9551 | 81 | 3542 | 0 | 0 | 0 |
| fr-keepout@v25-e9-r3 | 21 | 8 | 6 | 35 of 56 | 0.9572 | 0.9572 | 76 | 3537 | 0 | 0 | 0 |
| fr-keepout@v30-e9-r1 | 24 | 10 | 6 | 40 of 56 | 0.9610 | 0.9610 | 76 | 3537 | 0 | 0 | 0 |
| fr-keepout@v30-e9-r2 | 23 | 10 | 6 | 39 of 56 | 0.9609 | 0.9609 | 73 | 3534 | 0 | 0 | 0 |
| fr-keepout@v30-e9-r3 | 24 | 9 | 6 | 39 of 56 | 0.9612 | 0.9612 | 59 | 3520 | 0 | 0 | 0 |
| fr-keepout@v31-e9-r1 | 25 | 10 | 6 | 41 of 56 | 0.9775 | 0.9775 | 30 | 3491 | 0 | 0 | 0 |

Layout numbers on the clean boards (means; beside the clean count, never a tier):

| run | n | side_by_side | wasted_mm2 | via_spots | area_per_join_mm2 |
|---|---|---|---|---|---|
| fr-keepout@v34-e9-r1 | 44 | 0.0491 | 22.1396 | 12.7045 | 10.4259 |
| fr-keepout@v25-e9-r1 | 37 | 0.0439 | 19.7151 | 10.5676 | 10.4533 |
| fr-keepout@v25-e9-r2 | 36 | 0.0451 | 20.3328 | 10.9167 | 10.4838 |
| fr-keepout@v25-e9-r3 | 35 | 0.0462 | 20.2632 | 11.0286 | 10.5396 |
| fr-keepout@v30-e9-r1 | 40 | 0.0471 | 19.3334 | 10.9750 | 10.1836 |
| fr-keepout@v30-e9-r2 | 39 | 0.0483 | 19.0860 | 10.9744 | 10.0781 |
| fr-keepout@v30-e9-r3 | 39 | 0.0477 | 19.6621 | 10.8718 | 10.2977 |
| fr-keepout@v31-e9-r1 | 41 | 0.0444 | 22.1199 | 12.0488 | 10.6670 |

Rules: scoreboard/tools/e9_tables.py docstring. Rows sha256 and trees: the .json beside this file.
