---
name: plan-version-precheck-referee-tolerance
description: Before registering a small-gain post-pass version (E501 s3, opens -8..-13%, no board clean), pre-check offline with eval.compare on synthetic summaries — per-board T2 tol 0.005 and vias on T5 can make it a tie
metadata:
  type: feedback
---
A stage that cuts opens a little but cleans no board may tie on the Referee's per-board tiers (T2 must rise by more than 0.005 per board; then T4/T5, where added vias count against it). Promotion needs condition 3 (T2 interval above 0, or dominates_t0_t3).

**Why:** E501 s2 cut opens 109->95/98/91 on stored v63 boards; finisher v2 had one "gain on opens only" run (own-finisher-v2, e14) that was never confirmed or stacked. Spending ~3 Referee runs blind risks an inconclusive verdict.

**How to apply:** In the version step's bead, put first an offline pre-check: synthetic A summaries (stored champion rows with the post-pass tiers swapped in) v stored B, `python3 -m eval.compare A B`, report condition 3 and vias; register only if it holds in >=2 of 3 runs. Also check scoreboard/evaluated.txt for whether a "known gain" was ever confirmed. Related: [[plan-gate-on-subcause-vs-version-check]].
