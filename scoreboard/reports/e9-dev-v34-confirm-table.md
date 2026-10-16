# e9 table, dev-v2-rs (clean boards per size band; small/medium/large = 26/13/17 boards)

| run | clean small | clean medium | clean large | clean | mean T2 | mean T2 uncensored | counted errors | T3_all | censored | T2 none | cap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| fr-keepout@v34-e9-r1 | 25 | 13 | 6 | 44 of 56 | 0.9804 | 0.9804 | 32 | 3493 | 0 | 0 | 0 |
| fr-keepout@v34-e9-r2 | 25 | 13 | 6 | 44 of 56 | 0.9807 | 0.9807 | 18 | 3479 | 0 | 0 | 0 |
| fr-keepout@v34-e9-r3 | 24 | 13 | 6 | 43 of 56 | 0.9791 | 0.9791 | 23 | 3484 | 0 | 0 | 0 |
| fr-keepout@v30-e9-r1 | 24 | 10 | 6 | 40 of 56 | 0.9610 | 0.9610 | 76 | 3537 | 0 | 0 | 0 |
| fr-keepout@v30-e9-r2 | 23 | 10 | 6 | 39 of 56 | 0.9609 | 0.9609 | 73 | 3534 | 0 | 0 | 0 |
| fr-keepout@v30-e9-r3 | 24 | 9 | 6 | 39 of 56 | 0.9612 | 0.9612 | 59 | 3520 | 0 | 0 | 0 |

Layout numbers on the clean boards (means; beside the clean count, never a tier):

| run | n | side_by_side | wasted_mm2 | via_spots | area_per_join_mm2 |
|---|---|---|---|---|---|
| fr-keepout@v34-e9-r1 | 44 | 0.0491 | 22.1396 | 12.7045 | 10.4259 |
| fr-keepout@v34-e9-r2 | 44 | 0.0492 | 21.9577 | 12.7273 | 10.4217 |
| fr-keepout@v34-e9-r3 | 43 | 0.0505 | 22.4542 | 12.9302 | 10.0906 |
| fr-keepout@v30-e9-r1 | 40 | 0.0471 | 19.3334 | 10.9750 | 10.1836 |
| fr-keepout@v30-e9-r2 | 39 | 0.0483 | 19.0860 | 10.9744 | 10.0781 |
| fr-keepout@v30-e9-r3 | 39 | 0.0477 | 19.6621 | 10.8718 | 10.2977 |

Rules: scoreboard/tools/e9_tables.py docstring. Rows sha256 and trees: the .json beside this file.
