# line_gain: joint-search@v5 (3 runs) vs joint-search@v4 (pin v34) (place-v2-rs, e9)

In short: the placement search that routes every placement variant of the nearly clean boards at once (joint-search
version 5) is a confirmed gain on the 35-board placing-and-routing suite, with the newer router (version 34) inside.
It ends clean on 21 boards in each of its 3 runs, against 19 for the line's best so far (joint-search version 4, one
run with the same router); the 2 extra boards are both medium-sized (121 to 250 pads), and no board clean before is
lost. No board gets a new short or integrity failure: the one board with a short, NavigationThing, has it in every
run on both sides. This report promotes nothing; the provisional-champion step (pcb-vy4g) acts on it.

Inputs (added by hand, cycle 20261016-210220-c1): rows of runs 1-3 (jobs pin34-js5-screen-20261016-182903,
pin34-js5-r2-20261016-192022, pin34-js5-r3-20261016-202122; all exit 0, 35 of 35 boards, none censored, placer
3361f630, inner router pin runs/referee/pcb-it1r/pin_v34.json) and joint-search-v4's pin-v34 run 1 (job
pin34-js4-20261016-174220); table e9-place-js5-confirm-table.md; verdict cfg runs/referee/pcb-3wlk/gain_cfg.json,
written before runs 2 and 3 had rows. Short board names from runs/referee/pcb-3wlk/t1_boards.py (read after the verdict).

Verdict: **line_gain yes** (program.md gain rule (Plateau and pivot rules), 3 runs against 1: way (a) more clean boards with guards G; clean in every run 21 vs 19 (+2), lost 0, T0/T1 added 0, mean T2 +0.001031).

| | small | medium | large | clean in every run | per run | mean T2 |
|---|---|---|---|---|---|---|
| joint-search@v4 (pin v34) | 11 | 7 | 1 | 19 | 19 | 0.9519 |
| joint-search@v5 | 11 | 9 | 1 | 21 | 21/21/21 | 0.9529 |

Gained (2): WeatherSpot_Weather_station_unit, iCE40-IO_ICE40-IO_Rev_A.
Lost (0): none.
T0/T1 failures added: none. Mean T2 change +0.001031 (floor -0.005).
Flips (clean in some joint-search@v5 runs, not all): none.

Layout (deciding only at equal clean) over the 1 boards clean on both sides whose placed bytes differ in every run (19 clean on both sides, 1 differ in some run):

| number | n | best | cand | n (all clean in both) | best | cand |
|---|---|---|---|---|---|---|
| side_by_side | 1 | 0.0000 | 0.0000 | 19 | 0.0501 | 0.0501 |
| wasted_mm2 | 1 | 5.3375 | 6.7068 | 19 | 15.0994 | 15.4071 |
| via_spots | 1 | 2.0000 | 3.0000 | 19 | 10.1053 | 10.0702 |
| area_per_join_mm2 | 1 | 9.7295 | 11.9149 | 19 | 7.5624 | 7.6805 |

Censored: {"joint-search-v5-place-v2-rs-e9-pin34-r1": [], "joint-search-v5-place-v2-rs-e9-pin34-r2": [], "joint-search-v5-place-v2-rs-e9-pin34-r3": [], "joint-search-v4-place-v2-rs-e9-pin34-r1": []}. P0 failures: {"joint-search-v5-place-v2-rs-e9-pin34-r1": [], "joint-search-v5-place-v2-rs-e9-pin34-r2": [], "joint-search-v5-place-v2-rs-e9-pin34-r3": [], "joint-search-v4-place-v2-rs-e9-pin34-r1": []}.

Rules: scoreboard/tools/e9_place_gain.py docstring (frozen before runs 2 and 3 existed); rows re-hashed against the table (sha256 in the .json). Promotes nothing.
