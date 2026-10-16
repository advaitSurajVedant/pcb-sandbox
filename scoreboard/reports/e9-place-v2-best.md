# Placement line's best on place-v2-rs under e9 (Best rule, one run each)

Best: **placement-v4-place-v2-rs-e9-r1** (rule 3 equal clean boards (13), layout undecided (A better ['via_spots'], B better ['side_by_side', 'wasted_mm2', 'area_per_join_mm2']); default placement-v4-place-v2-rs-e9-r1).

Layout numbers over each run's clean boards, the version's beside the designer's (same boards):

| run | clean (s/m/l) | n | side by side | designer | wasted mm2 | designer | via spots | designer | area/join mm2 | designer |
|---|---|---|---|---|---|---|---|---|---|---|
| grid-place-v2-rs-e9-r1 | 2 (1/1/0) | 2 | 0.2551 | 0.0885 | 52.4892 | 21.3656 | 10.5000 | 0.5000 | 17.7567 | 12.8594 |
| placement-v4-place-v2-rs-e9-r1 | 13 (9/3/1) | 13 | 0.0562 | 0.0742 | 16.1808 | 29.5725 | 6.4615 | 6.0000 | 8.4451 | 10.0348 |
| joint-search-v2-place-v2-rs-e9-r1 | 13 (9/3/1) | 13 | 0.0562 | 0.0742 | 15.7796 | 29.5725 | 6.6154 | 6.0000 | 8.4402 | 10.0348 |

Paired over the 13 boards clean in both placement-v4-place-v2-rs-e9-r1 (A) and joint-search-v2-place-v2-rs-e9-r1 (B):

| number | n | A | B |
|---|---|---|---|
| side_by_side | 13 | 0.0562 | 0.0562 |
| wasted_mm2 | 13 | 16.1808 | 15.7796 |
| via_spots | 13 | 6.4615 | 6.6154 |
| area_per_join_mm2 | 13 | 8.4451 | 8.4402 |

Better = higher side by side, lower wasted gaps, via spots and area per connection. Rules: the tool's docstring. Rows re-hashed against the table.
