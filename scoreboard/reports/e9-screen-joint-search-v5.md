# SCREEN: joint-search-v5-place-v2-rs-e9-pin34-r1 vs the placement line's e9 best joint-search-v4-place-v2-rs-e9-pin34-r1 (place-v2-rs, one run each)

Word: **SCREEN PASS** (a (clean boards)).

| | small | medium | large | clean | mean T2 | T0/T1 failures |
|---|---|---|---|---|---|---|
| joint-search-v4-place-v2-rs-e9-pin34-r1 | 11 | 7 | 1 | 19 of 35 | 0.9519 | 1 |
| joint-search-v5-place-v2-rs-e9-pin34-r1 | 11 | 9 | 1 | 21 of 35 | 0.9527 | 1 |

Gained (2): WeatherSpot_Weather_station_unit, iCE40-IO_ICE40-IO_Rev_A.
Lost (0): none.
T0/T1 failures added: none. Mean T2 change: +0.000856 (floor -0.005).

Layout over the 19 boards clean in both (better = higher side by side, lower wasted gaps, via spots, area per connection):

| number | n | best | cand |
|---|---|---|---|
| side_by_side | 19 | 0.0501 | 0.0501 |
| wasted_mm2 | 19 | 15.0994 | 15.4231 |
| via_spots | 19 | 10.1053 | 10.0526 |
| area_per_join_mm2 | 19 | 7.5624 | 7.6807 |

Cand better on: via_spots; best better on: side_by_side, wasted_mm2, area_per_join_mm2.

Each run's clean-board layout beside the designer's (same boards):

| run | n | side by side | designer | wasted mm2 | designer | via spots | designer | area/join mm2 | designer |
|---|---|---|---|---|---|---|---|---|---|
| joint-search-v4-place-v2-rs-e9-pin34-r1 | 19 | 0.0501 | 0.0880 | 15.0994 | 25.9919 | 10.1053 | 11.8421 | 7.5624 | 8.3823 |
| joint-search-v5-place-v2-rs-e9-pin34-r1 | 21 | 0.0562 | 0.0956 | 15.9657 | 28.0252 | 11.0476 | 17.4286 | 7.4631 | 8.3974 |

One run each: a screen, not a line_gain verdict. Rules: scoreboard/tools/e9_screen.py docstring; rows re-hashed against the table (sha256 in the .json).
