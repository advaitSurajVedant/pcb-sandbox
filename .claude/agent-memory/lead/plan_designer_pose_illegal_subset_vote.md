---
name: plan-designer-pose-illegal-subset-vote
description: When a designer-pinned diagnose arm fails our P0 (E589 ExG U7/U8/U9 over P19 pad box), vote with a legal subset + symmetric control, waived full set as labelled tiebreak
metadata:
  type: project
---
Designer-pose arm illegal under our P0 (E589 ExG, 12-06): vote with the legal subset (U1,U5,U6) and a control pinning the SAME subset at our poses; add the full set with only that one rule waived as a labelled, non-voting tiebreak (subset understates gap closed: BIG robust, SMALL weak; tiebreak BIG v subset SMALL = in between). Waived rows still need 0 shorts.
**Why:** the main bet the word feeds can only use legal poses; a waived voter can't tell "positions matter" from "forbidden positions matter".
**How to apply:** launcher patch is its own builder step (gpu-run takes committed code only); rewrite the launch bead's description (validity "every row P0 ok" would fail waived rows); +1 budget. Related [[plan-hybrid-arm-void-check-designer-p0]].
