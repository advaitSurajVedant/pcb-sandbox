# The structure-score check repeated on the fresh 600-second runs (pcb-nc4l; Referee, cycle 20261021-190712-c1)

In short: the owner chose answer (a) on 2026-10-21: count open spaces, wasted gaps and via spots per connection
drawn, weigh the five numbers equally, and repeat the check on the fresh 600-second runs before the score counts.
Repeated with the check's rules unchanged, the answer is again **no**. Sentence for STATUS.md:

> On the fresh 600-second runs (56 routing boards and 35 placing boards, one run each), boards whose first routing
> pass had the better tidiness score (the five numbers weighted equally, three of them now per connection drawn, each
> against the designer's board) did not end up clean more often: within each size band the better half was clean 3.5
> points less often than the worse half (chance alone gives a gap this size 59% of the time). This is the second no,
> so the score stays shown for every board and decides nothing.

Informational until the release after e10. Rules: runs/referee/pcb-nc4l/check_stage.py (sha256 e6b306f0..., the
same file as step 2, imported, not copied) driven by runs/referee/pcb-nc4l/check_e10.py (sha256 f9c2ca10...: only the
inputs change); structure numbers by scoreboard/tools/structure_score.py VERSION 3 (sha256 3dcdbfac..., commit
958e275a). Hashes taken before any result was read (runs/referee/pcb-nc4l/e10_rules.sha256). Machine copy:
scoreboard/reports/structure-check-e10.json.

## What was measured
- Runs: v34's e10 run 1 on dev-v2 (runs/eval/fr-keepout@v34-e10-r1, the published e10 bar, 42 of 56 clean) and
  joint-search-v5's e10 run 1 on place-v2 (pin v34, 19 of 35 clean). One run each, so a board is clean or not.
- Stage (before the finishing pass): the board right after the first Freerouting pass, rebuilt from the stored
  session, as in step 2. Built on all 91 boards, 0 errors, 0 boards without a session.
- Numbers (the one change): open spaces, wasted gaps and via spots divided by the connections drawn on that board
  (its pads minus the separate pieces they form through their own net's copper), on the stage and on the designer's
  board alike; wires side by side and bundle breaks as before. Score, split, strata and permutation test unchanged.
- Self-check (the request's verify): e9's stored layout numbers reproduced on 252 of 273 e9 board runs, the same 21
  as step 2; on the e10 runs 84 of 91, the other 7 being exactly the 7 boards whose stored routed file still holds
  copper the scorer deleted (Aleste, Horticulture, OpenHardwareExG, P8000 routing; LiPoSensor, OpenHardwareExG,
  clock_cb2 placing). Scoreboard tests: all pass (654 with one new test of the per-connection count, 3 skipped).

## The table (boards; clean share = clean boards / boards)
| suite / band | boards | better half clean | worse half clean | better - worse |
|---|---|---|---|---|
| routing / small | 26 | 0.923 (13) | 1.000 (13) | -0.077 |
| routing / medium | 13 | 0.667 (6) | 0.857 (7) | -0.191 |
| routing / large | 17 | 0.500 (8) | 0.333 (9) | +0.167 |
| placing / small | 12 | 1.000 (6) | 0.833 (6) | +0.167 |
| placing / medium | 18 | 0.222 (9) | 0.556 (9) | -0.333 |
| placing / large | 5 | 0.500 (2) | 0.000 (3) | +0.500 |
| all, weighted by boards | 91 | | | **-0.035, p = 0.59: NO** |

Each number alone (informational, decides nothing; same split, p from 5000 shuffles): open spaces per connection
-0.169 (91 boards, p 0.99: the wrong way, the farthest of the five), side by side +0.073 (57, p 0.31), wasted gaps
per connection -0.069 (84), via spots per connection +0.019 (69), bundle breaks -0.092 (50). On the 30 boards that are
not clean, D = 0.000. Step 2 (e9, raw counts) gave -0.025, p 0.59; the per-band signs moved (routing medium -0.19 from
0.00, placing large +0.50 from -0.33), as one-run bands of 5 to 18 boards do.

## Notes for the lead
- Answer: NO, the second no. Per the plan (PLAN c20261021-163308-c1): the score stays shown and decides nothing; no
  weight fitting. These rows should not be used to fit weights (the same reason as step 2).
- Note for the owner (5 lines, plain words):
  1. The tidiness check failed again: on the fresh 600-second runs, with three numbers counted per connection drawn
     and equal weights, tidier first passes did not end up clean more often (3.5 points less often; chance 59%).
  2. Size bands disagree (large routing boards the expected way, medium routing and placing boards the other way),
     and none of the five numbers alone is far from chance; open spaces leaned the wrong way most.
  3. So the score stays shown for every board and decides nothing; clean boards decide everything, as you set.
  4. Options: keep it shown only (the Referee's pick: two checks, two noes, and weights fitted on these boards would
     be tuned on the check); or drop it from the plan's milestone; or a different test set in advance (for example,
     tidiness against the share of connections finished on boards that end not clean), which is a new rule for you.
  5. If you don't answer, the score stays shown and decides nothing.
- Inputs and per-board lines: runs/referee/pcb-nc4l/e10/ (records, stage records, selfcheck.json, check.json,
  check_table.txt).
