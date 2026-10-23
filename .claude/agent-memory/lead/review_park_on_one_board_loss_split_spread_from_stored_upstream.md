---
name: review-park-on-one-board-loss-split-spread-from-stored-upstream
description: REVIEW parking a line on a one-run, one-board loss where the upstream stage ended identically → reopen step 1 reruns only the later stages from the stored upstream state at both settings (no job)
metadata:
  type: feedback
---
When a pre-ruled gate parks a line because a one-run screen lost ONE board, and the Referee's stage lines show the
upstream stage (Freerouting) ended the same in every run, write the reopen's step 1 as: rerun only the later stages
(reroute, fallback) from that stored upstream state, 3x with the old setting and 3x with the new one. Lost every time
under the new setting = the switch; mixed = spread, and only then may the next screen rule name the board a flipper.

**Why:** v38 (power pour) lost Horticulture_Light_EQ (2026-10-22): FR end state equal in all 4 runs, the pour's 30 s
hold did not bind (run ended 128 of 530 s), so neither "time cost" nor "spread" was shown; a full re-screen costs a
job, this check costs minutes and no job.

**How to apply:** at the park, put the check in the row's next cell; don't pre-name the board a flipper without it.
Related: [[review-screen-gain-preRule-carrying-board]].

Same harness for a lever on a post-Freerouting stage (2026-10-22, pcb-sxa7 named the dangling guard for Horticulture):
spec its first test as seeds 1-3 OFF/ON from the stored Freerouting result (oz62 PART 1: scripts/fr_post_one.py,
fr_post_drive.py, ~260 s a process), not the builder's proposed 600 s fast-loop job; pre-rule "OFF clean on all seeds
= cannot read" -> only then the job.
