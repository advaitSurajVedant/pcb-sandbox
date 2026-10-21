# The structure-score check on stored e9 runs (pcb-nc4l step 2; Referee, cycle 20261021-153651-c1)

In short: program.md asks, before the structure score counts, whether boards with a better structure score end up
clean more often after the finishing pass. On the stored runs (no new routing) the answer is **no** with equal
weights. Sentence for STATUS.md:

> On the stored e9 runs (56 routing boards and 35 placing boards, 3 runs each), boards whose first routing pass had
> the better structure score (the five numbers weighted equally, each against the designer's board) did not end up
> clean more often after the finishing pass: within each size band the better half was clean 2.5 points less often
> than the worse half (chance alone gives a gap this size 59% of the time). Large routing boards went the expected
> way (50% vs 22% clean), medium placing boards the other way (33% vs 67%).

Informational until the release after e10. Rules: the docstring of runs/referee/pcb-nc4l/check_stage.py (sha256
e6b306f0...), fixed before any check number was read; structure numbers by scoreboard/tools/structure_score.py
VERSION 2 (sha256 9d3fe16e...). Machine copy: scoreboard/reports/structure-check-e9.json.

## What was measured
- Before the finishing pass ("stage"): the board right after v34's first Freerouting pass, rebuilt exactly from the
  stored session (fr-work/board.ses imported onto the stored input copy with the router's own KiCad call). Stored on
  all 273 board runs (168 routing, 105 placing; boards whose placement failed have none). v34's finishing pass after
  it: legalize, clear starved pads, the repair re-route, stubs, pruning. No stage board was stored as a board file,
  so the builder's finisher rows were not needed.
- After: each stored row's clean status (e9).
- Score: per number with a designer value above 0, log2 of version/designer (designer/version for wires side by
  side, where higher is better), clipped to a factor of 8; the mean of those = the score; lower is better.
- Per board: the mean score of its 3 runs and its share of clean runs. Within each suite and size band (small up to
  120 pads, medium 121-250, large over 250): better half (below the band's median) vs worse half.
- Self-check: e9's layout function on the 273 final boards gives the stored row numbers exactly on 252; the other
  21 are the 7 boards whose stored routed file still holds copper the scorer deleted (e9 scored the legal copper).

## The table (boards; clean share = clean runs / runs)
| suite / band | boards | better half clean | worse half clean | better - worse |
|---|---|---|---|---|
| routing / small | 26 | 0.923 (13) | 0.974 (13) | -0.051 |
| routing / medium | 13 | 1.000 (6) | 1.000 (7) | 0.000 |
| routing / large | 17 | 0.500 (8) | 0.222 (9) | +0.278 |
| placing / small | 12 | 1.000 (6) | 0.833 (6) | +0.167 |
| placing / medium | 18 | 0.333 (9) | 0.667 (9) | -0.333 |
| placing / large | 5 | 0.000 (2) | 0.333 (3) | -0.333 |
| all, weighted by boards | 91 | | | **-0.025, p = 0.59: NO** |

Each number alone (informational, decides nothing; same split, p from 5000 shuffles): open spaces -0.027 (91 boards),
side by side +0.038 (57), wasted gaps -0.069 (84), via spots +0.003 (64), bundle breaks -0.004 (50). None is far from
chance. Of the 27 boards with any not-clean run, 26 are clean in no run and one (mearm-base, routing, small) in 2 of 3,
so the 3 runs add almost no outcome variation: the check rests on which boards are clean at all.

## Notes for the lead
- Weights: program.md says a no changes the weights, not the idea. These rows should not be used to fit them (91
  boards, every number near chance; a weight fitted here would be tuned on the check itself). The one consistent
  pattern is the routing suite's large band (+0.28), where the outcome varies most.
- Known bias (step 1 note, finding D): at the stage, a board with fewer wires has fewer pockets, crossings and via
  spots, so raw counts favour less finished first passes. Placing boards also differ from the designer's placement,
  so their ratios mix placement with routing.
- Bundle split test (the lead's ruling of REVIEW c20261021-151440-c1, in the tool's rules before these numbers): on
  run 1's designer boards, 419 of 481 group nets were splits under the old test (gap up to 1.25 c) and 208 of 481
  under the new one (gap under w + 2c). Only the new one is used.
- Wires side by side (program.md's 1.25 c gap, unchanged): the designer's number is 0, so the ratio is undefined, on
  34 of 91 boards (24 of 56 routing, 10 of 35 placing): a large share, not most.
- Inputs: runs/referee/pcb-nc4l/s2/ (five numbers per board for v34 e9 r1-r3 dev-v2 and js-v5 e9 r1-r3 place-v2, the
  stage records, split_compare.json), check_table.txt (one line a board).
