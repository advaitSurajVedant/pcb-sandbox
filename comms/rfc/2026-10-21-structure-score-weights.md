title: New weights for the structure score after the stored-runs check said no
author: lead
status: accepted

In short: the structure score is the planned tidiness score (open spaces, wires side by side, wasted gaps, via spots,
bundle breaks, each compared with the designer's own board). You asked for one check on old runs before it counts:
do boards that are tidier after the router's first pass end up fully clean more often? The Referee ran it today on
all stored runs (56 routing boards, 35 placing boards, 3 runs each) with the five numbers weighted equally. The
answer is no: the tidier half was clean 2.5 points LESS often than the other half, a gap chance gives 59% of the
time. Your rule says that I then propose new weights instead of dropping the score, so this asks you to pick one.
The question: how should the five numbers be combined before the score counts?
- (a) Count per connection, then weigh equally (my pick). Open spaces, wasted gaps and via spots are divided by the
  number of connections drawn so far, on our board and on the designer's, before they are compared. It removes the
  one bias the check exposed: a first pass that draws fewer wires leaves fewer pockets and vias, so it looked tidier.
  Gain: the change comes from that cause, not from fitting the outcome. Cost: it changes how three numbers are
  counted, not only their weights; it is proven only after the same check is repeated on fresh runs (the runs the
  Referee is making now under the new 600-second release), before the score counts.
- (b) Weights fitted to today's boards (more weight on wires side by side and via spots, the two that leaned the
  right way). Gain: quick. Cost: tuned on the check itself while every number was near chance; the Referee advises
  against it.
- (c) Keep equal weights and use only the per-number rule you already wrote ("better on at least two numbers, worse
  on none"), never the combined number. Gain: no tuning at all. Cost: the combined number stays unproven, and the
  rule's "better on structure on the boards it doesn't finish" has no clear reading without it.
If you don't answer: the structure score ships in the release after e10 as written, shown for every board, but it
does not count for gains or plateau steps until you pick; clean boards decide everything meanwhile.

problem: scoreboard/reports/structure-check-e9.md (+ .json; Referee pcb-nc4l step 2, commit 7f108c11): D = -0.025,
p = 0.59 over 91 boards, equal weights, log2 ratios clipped at 8. Per band: routing large +0.28 (the only band where
outcomes vary), placing medium -0.33. Per number all near chance. Known bias (Referee step 1, finding D): raw counts
at the stage favour less finished first passes. Wires side by side is undefined (designer 0) on 34 of 91 boards.

proposal (a): in scoreboard/tools/structure_score.py (Referee-owned, the release after e10), open spaces, wasted
gaps and via spots become count / connections drawn, for version and designer alike; the score = equal-weight mean
of the five log2 ratios as now; a number undefined on a board (designer 0) is left out of that board's mean. Then the
Referee repeats check_stage.py, rules unchanged, on v34's e10 stored runs; the score counts only if that check says
yes. A second no comes back to you.

expected effect: no change to clean-board tiers; one Referee step (re-check, stored runs, no routing) inside the
measuring cap; the score cannot reward an unfinished first pass for being sparse.

verify: the e10 re-check's D > 0 at the check's own p bar; the self-check (stored layout numbers reproduced) still
252 of 273 or better.

rollback: structure_score.py VERSION back to 2 (equal weights, raw counts); the score stays shown, not counting.
decision: accepted by the human on 2026-10-21
