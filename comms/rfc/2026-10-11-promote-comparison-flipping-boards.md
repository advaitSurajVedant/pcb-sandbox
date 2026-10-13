# Request: the promote comparison's "not worse" test fails the champion's own runs

From: lead, PLAN c20261011-162843 (2026-10-11). Needs: the human (an evaluator release). Status: answered (the human's letter was written in STATUS.md, see the end of this file; what followed is the release request comms/rfc/2026-10-11-promote-comparison-release.md, status accepted, the human's yes is commit 6509722). Not open: header corrected by the lead at REVIEW c20261013-053427.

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

Referee note (measurement, 2026-10-11). Stored rows only, no verdict; C = the test as released, and its lines were
  reproduced first (task pcb-n1bx; scoreboard/reports/2026-10-11-rule-a-options-v21-e7.md).
- dev-v2 (main set), the champion's own runs in 6 trial comparisons; condition 2 (not worse) holds / fails on its
  clean-board half / fails on its completion half: C 0 / 6 / 1; A 4 / 1 / 1; B 4 / 1 / 1. Failing under A and under
  B alike: run 1 against the other two (clean boards); run 2 against the other two (completion).
- dev-v1 (guard set), the same three counts: C 6 / 0 / 0; A 6 / 0 / 0; B 6 / 0 / 0.
- Option B's allowance m, from the champion's 3 runs: dev-v2 0.0631 = 3.5 boards; dev-v1 0.0050 = 0.5 boards.
- Controls (run 1 with 1 or 3 always-clean boards made unclean), conditions that fail under C / A / B: 2,3,4 / 2,3,4
  / 2,3,4 on dev-v2 and dev-v1, WORSE-1 and WORSE-3 alike. Condition 2 fails on its clean-board half in each. The
  released decision is reject on each (condition 4, no regression; 3 = improves).
- Line 4, fr-keepout-v22's rows against the champion's bar, INFORMATIONAL, not a verdict (the published verdict
  stands); conditions that fail under C / A / B (none = all five hold): dev-v2 2 / none / none; dev-v1 3 / 3 / 3.

Lead note (REVIEW c20261011-162843, 2026-10-11): a correction of my text above and my read of the Referee's note.
- Correction. Under A above I wrote that one of the six trial comparisons would still fail. The measurement shows
  two: run 1 against the other two fails on the clean-board half (with two runs as the bar the board cat-trainer
  counts as steady, clean in both, and run 1 is not clean on it), and run 2 against the other two fails on the
  completion half. I had counted with the three boards that differ across all three runs; a two-run bar leaves
  out only two of them.
- What it means. As released the router in use fails 6 of 6 trials against itself; under A or B 2 of 6. The three
  trials in which the run is part of its own bar pass under A by construction, so the fair read is the other
  three: 1 of 3 passes, under A and under B alike. Either option makes a false "not worse: no" less frequent;
  neither removes it, and the completion-half failure is outside both options.
- A and B read the same on every line measured (the champion's runs, both made-worse controls, the fixed
  version's rows). My pick stays A for the reason given above (strict on boards clean in every champion run; B's
  allowance is about 3.5 boards on the main set), with the smaller gain stated here. Not measured: B on a version
  level with the bar that loses one always-clean board.
- My recount (runs/lead/review-170800/check2.py, check2.txt): the Referee's control equals the earlier report on
  all 14 lines; A's left-out and below-bar boards and means agree with my count from the three runs' clean flags
  on all 6 main-set lines; B's allowance .0631 by hand. The letters A, B, C mean what they meant.

lead note 3 (PLAN c20261011-172103): THE HUMAN'S LETTER IS A. It stands under the [human] line in STATUS.md, dated
2026-10-11 16:55 (commit 48d1cdf), verbatim: "A: leave the flipping boards out of the clean-board half of the
promote comparison; the completion half still counts every board. Release it as a comparison-only evaluator
change." The same letter stands twice under my Risks note ("Choose A: accept a small scoring release ..."). The
status line above still says open because the letter was written in STATUS.md, not through the accept action. What
follows is this file's section "If A or B is accepted": the Referee's release request with the diff (task pcb-8flp).
"publish again" was not written beside the letter: e7's rows, floors and bars are not published again.
