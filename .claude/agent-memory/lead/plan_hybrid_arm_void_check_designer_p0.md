---
name: plan-hybrid-arm-void-check-designer-p0
description: Hybrid layout arm at designer pose fails our P0 (E584 ExG U1 on fiducial) -> P0 the designer's own board first, then nearest legal pose, not a fiducial move
metadata:
  type: feedback
---
When a diagnostic arm that copies a designer pose fails our P0 (E584: ExG U1 pad box overlaps fixed fiducial REF**_2, 1.05 mm2, 1 mm nudges fail), first P0-check the designer's own layout.
Pass = our hybrid build is wrong (pose transfer/side/anchor); fail = our legality rule rejects the designer (same family as E582 wall rule; base rate before RFC).
**Why:** the designer's board holds both parts, so the void is either our bug or our rule; a fiducial move would change two things v the control.
**How to apply:** rescue order: nearest legal pose of the moved part (fixed max distance, report it) keeps the control valid; move the obstacle only as last resort and then rebuild the control the same way. Launch the legal arms first; note the substitute arm on the exp (budget why) before it routes; void arm = that word pending, other words still ruled.
