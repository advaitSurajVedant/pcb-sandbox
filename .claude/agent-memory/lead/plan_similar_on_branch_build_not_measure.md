---
name: plan-similar-on-branch-build-not-measure
description: Before opening a diagnose, run exp similar on the BUILD each CALL branch leads to (E552 dup of E268, ESCAPE branch = E271 already failed)
metadata:
  type: feedback
---
Run `lab.py exp similar` on the measure AND on each branch's build before `exp new`; exp new only prints "related" and creates anyway.
**Why:** 11-15 E552 (where bundle wires part) repeated E268 (v40 TAKEN 53%, FANOUT 37%) and its ESCAPE branch led to E271/E197 (failed). Stopped with no step spent.
**How to apply:** core line state is in comms/plans/core-line-2026-11-15.md (nine shapes failed); main bet moves to finishing boards when E553 closes unless owner answers. Related: [[plan-lesson-suggestion-already-tested]], [[plan-exp-new-created-despite-similar-print]].
