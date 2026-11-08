---
name: plan-branch-rests-on-untested-tool-behavior
description: Diagnose stop-rule branch named a Freerouting wire type (protect) nobody had tested (E458) -> extend the diagnose once for a toy check before the version
metadata:
  type: feedback
---
When a diagnose's stop rule picks a branch that depends on a tool behaviour never measured (E458: "protect lanes in pass 1 only", but E329's toy DSN only tested fix/shove_fix/untyped, and shove_fix acted as fix), extend the diagnose +1 no-job step for the toy check and the designer comparison, instead of opening the version.
**Why:** if protect acts as fix, the version repeats E312 (fixed lanes walled crossers); the stake was small (~375 mm, ~1% of the bus score), so a slot-spending version on an untested assumption is poor value.
**How to apply:** before opening a version from a diagnose branch, ask "which tool behaviour does this branch assume, and has a toy shown it?"; use same-layer crosser counts, not straight-line upper bounds, in lessons. Related: [[plan-blanket-fix-check-gainers-and-past-fails]].
