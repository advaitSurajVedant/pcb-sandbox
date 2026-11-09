---
name: plan-fr-rips-plan-check-why-before-fix-type
description: Stage trace says Freerouting erases the plan (E477 s2) and builder proposes fix/protect type → record already closed it; spec lane-occupancy split (crossers/empty/dangling) + selective fix arm vs same-job control
metadata:
  type: feedback
---
When a stage trace finds Freerouting (dsn->ses) erases planned bus wires (E477 s2, 11-09: Aleste D65-D79 217->44,
karabas J5-U6 109->0) and the builder's next step is "give them a fix/protect type", don't spec that: E329 found
movable trunks kept MORE side by side (+7000 mm) than fixed, E312/E458 found fix and protect block crossers.

**Why:** the trace says WHERE, not WHY; a blanket lock repeats a closed branch.
**How to apply:** next step measures, per plan wire on its layer, which other nets' ses copper took its lane →
crossers (version = group layer hop, 8.5) / empty (selective fix, new vs E329) / dangling ends (extend to pads).
Gate vs same-job plain control (FR output varies per run: J5-RN5 90 vs 46), not vs the scored run alone.
Related: [[plan-branch-rests-on-untested-tool-behavior]], [[plan-blanket-fix-check-gainers-and-past-fails]].
