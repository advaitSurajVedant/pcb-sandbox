# Request: the promote comparison's "not worse" test fails the champion's own runs

From: lead, PLAN c20261011-162843 (2026-10-11). Needs: the human (an evaluator release). Status: open.

In short: before a new router version may replace the one in use, the Referee runs a strict comparison, and one
of its conditions is "not worse". Today the Referee tried that comparison on the router in use itself: each of its
own three runs on our main set of 56 boards, against all three. The "not worse" condition failed for all three.
The cause is three boards that come out clean (fully routed, no rule errors) in some of the champion's runs and
not in others: as written, the test fails as soon as a version is unclean on one board the champion had clean in
any one run. So an equally good version reads "neither yes nor no" nearly every time, which is what this
morning's fixed router version got. It comes up now because every promotion goes through this comparison and the
next candidate, a search version, is being built; and a change to the comparison is a change of the evaluator,
which only you accept. The question: how should the "not worse" test treat boards that flip between the
champion's own runs?
- A (my pick): leave those boards (three today) out of the clean-board half of the test. The completion half
  still counts every board, and a board that is clean in all of the champion's runs but unclean for the candidate
  still rejects it. Gains: the champion's own runs pass the clean-board half (arithmetic from the Referee's table:
  without the three boards every difference is zero; one of the six trial comparisons would still fail, narrowly,
  on the completion half). Costs: a small evaluator release that changes only the comparison (one or two Referee
  steps, no routing, no board scored differently); and a version that makes a flipping board unclean every time
  is no longer stopped by this half. That case is real: the fixed router version left one connection open on one
  of the three boards in both of its runs.
- B: keep every board, but allow as much drop in clean boards as the champion's own runs show among themselves
  (about three boards of 56 today). Same release cost. Looser: a real loss of up to about three boards could pass.
- C: change nothing. Costs nothing. Then only a version that is clean on every board the champion had clean in
  any run can be promoted; equal or slightly better versions stay undecided, as today.
I would pick A: it removes only the boards that carry no information and keeps the hard reject. If you don't
answer: C holds. Nothing waits today: the router in use stays, and the fixed version's verdict stands as
published; this request changes no reading of it. Write the letter (A, B or C) under the [human] line in STATUS.md.

## Problem (facts; the Referee's report scoreboard/reports/2026-10-11-rule-a-null-v21-e7.md, recounted by the lead)
- eval/compare.py lines 170-171: condition 2 tests the lower end of the T2 interval and of the clean-share
  interval, each against -GATE_EPS (.005, line 28). A board's clean value is the share of its rows that are clean
  (line 49), so against a bar of 3 runs a board clean in 2 of them is 2/3.
- On 56 boards one board lower by 1/3 moves the mean by .00595, more than .005: runs c2 and c3 each have one
  board below the bar and two above, a positive mean, and still fail.
- dev-v2, v21's 3 composed e7 runs: clean boards by run 16 / 18 / 18; 16 boards clean in all runs, 37 in none,
  3 differ (cat-trainer_teensy_base_pcb, deskbot_breakout, hm-mod-rpi-rtc). Condition 2 fails in 3 of 3 runs
  against the own bar and in 3 of 3 with one run left out; no call reads promote. dev-v1: 0 of 3 and 0 of 3.
- fr-keepout-v22's published clean-share line (-.0238, -.0536 to 0) is run c1's line figure for figure.

## If A or B is accepted
The Referee writes the change and its tests as a release request of its own, with the diff; acceptance = the null
run again (the champion's own runs) and the two "made worse" controls. Rows, floors and bars of e7 are not
scored again, since no board's score changes; if you want them published again under the new release, write
"publish again" beside the letter (about 3 more Referee steps, no routing). Any new verdict for a version already
judged is a separate task after the release.

## Not known
- Whether three runs of the candidate (instead of one) would pass the unchanged test: no independent second set
  of champion runs is stored (the "fresh" runs cover 2 boards). By the arithmetic above one board lower by 1/3
  already fails, so I do not expect it to.
- What A and B read on the champion's runs, on two "made worse" controls and on the fixed version's rows: the
  Referee measures this on stored rows this cycle and appends a marked note below.
