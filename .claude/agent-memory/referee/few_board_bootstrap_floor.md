---
name: few-board-bootstrap-floor
description: Why a candidate that dominates the champion on T0-T3 but improves only 1-3 dev boards gets "inconclusive" (§6 condition 3), and how to explain it in reports
metadata:
  type: project
---
eval/compare.py condition 3_improves needs a bootstrap lo > 0 (T2 or clean pass), a T3 hi < 0, or a T0-T3 tie with
more wins than losses. With k positive paired differences out of n=97 and none negative, the 2.5th percentile is
exactly 0 while (1-k/97)^97 >= 0.025, so k <= 3 can never pass. Any T2 win also makes tied_t0_t3 false, and then T5
runtime losses decide W-L. First seen with v15 vs v13 on dev (pcb-3t3, 2026-10-08): 3-58-36, T2 3-0, conditions 1, 2,
4 and 5 hold, decision inconclusive. The human accepted RFC option A (ADR-0006, 2026-10-08): pcb-alb added
`dominates` (no T0..T3 loss and at least 1 T0..T3 win) to 3_improves in master eval/. Under it, v15 vs v13
promotes (informational). It counts only after the human names the new release, until then e2 still floors.
k = 4 is the edge: v16 vs v13 (pcb-xu1) promoted under e2 with T2 lo +0.0001. The 4th win was bms-c1 at +.0072
(just above T2_TOL, 273 of 300 s). With that row tied, decide() gives inconclusive. So run a leave-one-out on the
smallest win and report it as a robustness note (runs/referee/xu1_sens.py).

**Why:** single-board GitHub fixes are the builder's usual increment. Without this explanation, an "inconclusive"
reads like a referee bug or a hidden regression.
**How to apply:** when a candidate is inconclusive with zero T0-T3 losses, say so in the notes and close reason,
and give the number of differing boards. Never relax §6 without an approved evaluator release. A candidate scored
after v15 still compares against v13, which stays champion. Related: [[champion-run-lookup]], [[e1-release-freeze]].
