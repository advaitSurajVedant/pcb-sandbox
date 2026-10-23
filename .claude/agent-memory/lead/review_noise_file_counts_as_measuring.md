---
name: review-noise-file-counts-as-measuring
description: A Referee noise-floor file (new scoreboard/tools script + tests from stored runs) counts as measuring (scorer work) in the 1-in-5 cap, even if the PLAN called it "not measuring"
metadata:
  type: feedback
---

A Referee step that writes a noise file (scoreboard/tools/noise_eN.py, its test, a report) from stored runs is scorer
work under program.md's measuring cap ("measuring, re-measuring or scorer work"), even though it launches no run.

**Why:** PLAN c20261022-191853-c1 labelled pcb-gpui part 1 "not measuring"; at REVIEW the Referee had written new scorer
tooling and a report ("I measured how much v40 varies"), so I recounted it as measuring (4 of 20, 501f32bc) and the next
measure moved 8 steps out. Mislabelling it would have let a 5th measure in.

**How to apply:** at PLAN, label any noise/floor/release/report task "measuring" when you count the share; only a router
or placement candidate's screen/confirm is not measuring. Related: [[review-recount-measuring-share-from-commits]].
Also from this cycle: a stored-first-pass replay that reads CANNOT READ (OFF clean 3/3) means the loss shows only in full
runs; size the next fast loop by stored runtime_s (Hort 226-254 s → 2 foreground calls of 3 runs, no job).
