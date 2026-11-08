---
name: plan-local-hop-fails-block-is-ribbon-path
description: E444 lifting all foreign copper in 6 mm at 12 blocked crossings freed 1/12 → block is the ribbon's whole path; next = which pin-only rule picks the designer's gap (E445)
metadata:
  type: project
---
A local fix at a crossing (lift ribbon, hop layer, via row) is ruled out when the all-foreign control arm in the same window also fails: E444 6 mm all-lifted 1/12, 10 mm 8/12 but 270-330 segments lifted.

**Why:** the blockage spans the ribbon's path (wrong pad gap, E440: 77/95 Aleste opens), not the crossing point.

**How to apply:** always include an all-foreign control arm in lift tests; if the control fails, skip hop/via-row versions and go to gap choice (E445: rules R1 crossing ratsnest, R2 pin line, R3 via room vs designer gap). Cap 4/3 held by scoring versions → follow-up version waits for a verdict. Related [[plan-hop-needs-free-layer-check-rows]], [[plan-diag-where-then-unit-before-version]].
