---
name: plan-identical-pair-numbers-recount-before-launch
description: Gate passed on a sum of two bundles that read identical after an asymmetric change (E475 s2 75.7+75.7) -> recount per bundle id inside the launch step, launch only if distinct
metadata:
  type: feedback
---
E475 s2: dropping a J5-RN5-only wire left J5-RN5 = RN5-U6 = 75.7 mm exactly (s1 was 83.4/76.0). Identical values after an asymmetric change = likely one number reported twice; if so the true sum (~76) is below plain (77.6) and the run tests a loss.

**Why:** gates on summed per-bundle mm have been fooled by text tails and keying before ([[plan-rows-bundle-text-is-tail]]).
**How to apply:** when a summed gate's parts match to 0.1 mm, make the first action of the launch bead a per-bundle-id recount, launch only if ids differ and the sum holds; pre-register GO bars and stage reads in the same bead so a pass costs no extra step.
