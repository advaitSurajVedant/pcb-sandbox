# SCREEN: placement-v6-place-v2-rs-e9-r1 vs the placement line's e9 best placement-v4-place-v2-rs-e9-r1 (place-v2-rs, one run each)

Word: **SCREEN FAIL** (clean change +0 (needs +2) and large change +0 (needs +1); layout way not met: cand better on ['side_by_side', 'wasted_mm2', 'area_per_join_mm2'], best better on ['via_spots']).

| | small | medium | large | clean | mean T2 | T0/T1 failures |
|---|---|---|---|---|---|---|
| placement-v4-place-v2-rs-e9-r1 | 9 | 3 | 1 | 13 of 35 | 0.9190 | 1 |
| placement-v6-place-v2-rs-e9-r1 | 9 | 3 | 1 | 13 of 35 | 0.9205 | 0 |

Gained (0): none.
Lost (0): none.
T0/T1 failures added: none. Mean T2 change: +0.001466 (floor -0.005).

Layout over the 13 boards clean in both (better = higher side by side, lower wasted gaps, via spots, area per connection):

| number | n | best | cand |
|---|---|---|---|
| side_by_side | 13 | 0.0562 | 0.0562 |
| wasted_mm2 | 13 | 16.1808 | 15.7796 |
| via_spots | 13 | 6.4615 | 6.6154 |
| area_per_join_mm2 | 13 | 8.4451 | 8.4402 |

Cand better on: side_by_side, wasted_mm2, area_per_join_mm2; best better on: via_spots.

Each run's clean-board layout beside the designer's (same boards):

| run | n | side by side | designer | wasted mm2 | designer | via spots | designer | area/join mm2 | designer |
|---|---|---|---|---|---|---|---|---|---|
| placement-v4-place-v2-rs-e9-r1 | 13 | 0.0562 | 0.0742 | 16.1808 | 29.5725 | 6.4615 | 6.0000 | 8.4451 | 10.0348 |
| placement-v6-place-v2-rs-e9-r1 | 13 | 0.0562 | 0.0742 | 15.7796 | 29.5725 | 6.6154 | 6.0000 | 8.4402 | 10.0348 |

One run each: a screen, not a line_gain verdict. Rules: scoreboard/tools/e9_screen.py docstring; rows re-hashed against the table (sha256 in the .json).
