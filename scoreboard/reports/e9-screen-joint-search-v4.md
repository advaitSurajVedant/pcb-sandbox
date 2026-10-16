# SCREEN: joint-search-v4-place-v2-rs-e9-r1 vs the placement line's e9 best placement-v4-place-v2-rs-e9-r1 (place-v2-rs, one run each)

In short: Joint search v4 (it routes placement-v4's placement first, then tries other placements of the boards that
came close, in the time the pinned router leaves unused) placed and routed the 35-board placement suite once under the
clean rule (evaluator e9, 300 s placing + 300 s routing a board). It made 16 boards clean (9 small, 6 medium, 1 large)
against 13 for the placement line's best, placement-v4 (9 small, 3 medium, 1 large; one e9 run). It gains 3 medium
boards (ThinkerShield, bee-light-measurement-matrix, fan_controller), loses none of placement-v4's 13, adds no
integrity failure or short (NavigationThing's one T1 failure is on both sides), and its average completion is higher
(+0.0103). So the screen's rule (a) holds: SCREEN PASS. One run each, so this is a screen, not a gain verdict: the
two confirm runs decide. No answer needed.

Inputs: release e9 (job worktree commit 0bf541e6; the e9 tree guard read ok at launch, tree e9+h3, 1001 files).
joint-search-v4 r1: job e9-js4-screen-20261016-084954 (placer commit f51787f3, command `router.search.place_search
INPUT FIXED OUT --budget-s 300 --v4`; pinned inner router fr-keepout v21 f5d8428, 300 s, seed 0; CPUs 8-15,24-31,
4 jobs; started 08:49:54, exit 0 at 09:32:46; placer wall 5179 s summed (max 274 s), router wall 3934 s summed (max
266 s); 1-minute load at board start at most 10.65; none censored, no placer, router or scorer failure; P0 fails 0).
placement-v4 r1: the published e9 run (pcb-mrxc, tree 7b1df7f2). Table: scoreboard/reports/e9-screen-joint-search-v4-table.md/.json
(ok, no problems). Word: scoreboard/tools/e9_screen.py (frozen, pcb-u99l's rule, lead ruling PLAN c20261015-221552).

Word: **SCREEN PASS** (a (clean boards)).

| | small | medium | large | clean | mean T2 | T0/T1 failures |
|---|---|---|---|---|---|---|
| placement-v4-place-v2-rs-e9-r1 | 9 | 3 | 1 | 13 of 35 | 0.9190 | 1 |
| joint-search-v4-place-v2-rs-e9-r1 | 9 | 6 | 1 | 16 of 35 | 0.9294 | 1 |

Gained (3): ThinkerShield_ThinkerShield, bee-light-measurement-matrix_bee-light-measurement-matrix, fan_controller_fan_controller.
Lost (0): none.
T0/T1 failures added: none. Mean T2 change: +0.010335 (floor -0.005).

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
| joint-search-v4-place-v2-rs-e9-r1 | 16 | 0.0537 | 0.0885 | 15.6832 | 28.9307 | 7.8750 | 8.8750 | 7.8066 | 8.9986 |
| placement-v4-place-v2-rs-e9-r1 | 13 | 0.0562 | 0.0742 | 16.1808 | 29.5725 | 6.4615 | 6.0000 | 8.4451 | 10.0348 |

One run each: a screen, not a line_gain verdict. Rules: scoreboard/tools/e9_screen.py docstring; rows re-hashed against the table (sha256 in the .json).
