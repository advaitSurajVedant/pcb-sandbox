---
name: plan-trim-ruled-out-compare-arm-vs-ceiling
description: E438 trimming hypothesis false (5 of 5797 mm); never-laid = chain_trunk gap order (E321) → diagnose E440 compares stored E322 arm vs E315 ceiling boards
metadata:
  type: project
---
The ribbon length lost on planned Aleste/karabas pairs is never laid by chain_trunk (5792 of 5797 mm), not trimmed by extract() (E438 s2, 11-08).
Past runs already hold both ends: E322 shared-gap lay laid all trunks but walled crossings (125 open) and E315 designer bus copper fixed (61 open).

**Why:** before a new core lay version, compare existing arm boards open by open (no job) instead of another run.
**How to apply:** read runs/builder/e440/s1.md; wrong layer ≥ half of extra opens → layer pick per trunk; else gap pick. Related [[plan-builder-remainder-as-cause]].
