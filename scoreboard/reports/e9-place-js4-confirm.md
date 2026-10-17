# line_gain: joint-search@v4 (3 runs) vs placement-v4 (place-v2-rs, e9)

In short: the placement search that tries other placements of the nearly clean boards (joint-search version 4) is a
confirmed gain on the 35-board placing-and-routing suite. It ends clean on 16 boards in each of its 3 runs, against
13 for the line's best so far (placement version 4, one run); the 3 extra boards are all medium-sized (121 to 250
pads), and no board clean before is lost. No board gets a new short or integrity failure: the one board with a short,
NavigationThing (one bridge through copper that has no net), has it in every run on both sides. This report promotes
nothing; the provisional-champion step (pcb-it1r) acts on it.

Inputs (added by hand, cycle 20261016-164638-c1): rows of runs 1-3 (jobs e9-js4-screen-20261016-084954,
e9-js4-confirm-r2-20261016-094412, e9-js4-confirm-r3-20261016-102837; all exit 0, 35 of 35 boards, none censored,
placer f51787f3) and placement-v4's e9 run 1; table e9-place-js4-confirm-table.md; verdict tool
scoreboard/tools/e9_place_gain.py sha256 0e27311b (frozen before runs 2 and 3 existed, unchanged at reading) with
runs/referee/pcb-2mk2/gain_cfg.json (written before any run 2 or 3 row).

Verdict: **line_gain yes** (program.md gain rule (Plateau and pivot rules), 3 runs against 1: way (a) more clean boards with guards G; clean in every run 16 vs 13 (+3), lost 0, T0/T1 added 0, mean T2 +0.009521).

| | small | medium | large | clean in every run | per run | mean T2 |
|---|---|---|---|---|---|---|
| placement-v4 | 9 | 3 | 1 | 13 | 13 | 0.9190 |
| joint-search@v4 | 9 | 6 | 1 | 16 | 16/16/16 | 0.9286 |

Gained (3): ThinkerShield_ThinkerShield, bee-light-measurement-matrix_bee-light-measurement-matrix, fan_controller_fan_controller.
Lost (0): none.
T0/T1 failures added: none. Mean T2 change +0.009521 (floor -0.005).
Flips (clean in some joint-search@v4 runs, not all): none.

Layout (deciding only at equal clean) over the 0 boards clean on both sides whose placed bytes differ in every run (13 clean on both sides, 0 differ in some run):

| number | n | best | cand | n (all clean in both) | best | cand |
|---|---|---|---|---|---|---|
| side_by_side | 0 | - | - | 13 | 0.0562 | 0.0562 |
| wasted_mm2 | 0 | - | - | 13 | 16.1808 | 15.7796 |
| via_spots | 0 | - | - | 13 | 6.4615 | 6.6154 |
| area_per_join_mm2 | 0 | - | - | 13 | 8.4451 | 8.4402 |

Censored: {"joint-search-v4-place-v2-rs-e9-r1": [], "joint-search-v4-place-v2-rs-e9-r2": [], "joint-search-v4-place-v2-rs-e9-r3": [], "placement-v4-place-v2-rs-e9-r1": []}. P0 failures: {"joint-search-v4-place-v2-rs-e9-r1": [], "joint-search-v4-place-v2-rs-e9-r2": [], "joint-search-v4-place-v2-rs-e9-r3": [], "placement-v4-place-v2-rs-e9-r1": []}.

Rules: scoreboard/tools/e9_place_gain.py docstring (frozen before runs 2 and 3 existed); rows re-hashed against the table (sha256 in the .json). Promotes nothing.
