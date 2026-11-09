---
name: plan-failure-moves-downstream-measure-existence
description: When a patch line (E465-E470 karabas) keeps moving the failure one stage on, stop and measure whether the target shape exists at all (corridor + designer split) before another version
metadata:
  type: feedback
---
Six karabas pin-row-end patches each fixed one stage and exposed the next (E470 s2: ends built 6/6, then ribbon search 1-2/25-40 tries, pad-hit 562 mm). At the stop, open a 1-step diagnose that asks whether the target exists (grid A* corridor with true clearance; designer's own split points) — E471.
**Why:** another patch would repeat the pattern; E447/E448/E453 (per-gap) were already measured, so check exp show lessons in full before naming an "untested" branch.
**How to apply:** at a stop after a chain of stage-by-stage fixes, carry the directive to a diagnose with a two-way rule (exists → replace the part; doesn't → move board), not a new version.
