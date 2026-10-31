---
name: plan-test-never-ran-plumbing-extend-bisect
description: When an experiment's budget ends with the feature built but its GO test never run because of a plumbing fault, extend once with a bisect bead (new part vs proven part) instead of stopping untested (E278 s4)
metadata:
  type: feedback
---
E278 s4 (10-31): laned ribbons laid and validated (srambo 9/9), but Freerouting routed 0/126 pad->stand-in halves with lanes in the DSN, while E276's stand-ins without lanes routed 66/66. Budget 4/4 used, GO test never ran.

Rule: extend once (`lab.py exp budget E<n> --add 1 --why "..."`) when the idea is untested only because of a fault, and spec the step as a bisect: arm (a) the proven part alone, (b) the new part alone, (c) the full scheme reduced to one unit; diff the artifact against the last working one; then the GO numbers. "No fix in that step = stop; lesson names the arm."

**Why:** stopping leaves a lesson "not tested", which the next experiment can't build on; a bisect that isolates the faulty part is a usable lesson either way.
**How to apply:** only once per experiment and only when a prior experiment proved the other half works; otherwise stop. `exp budget` needs `--why`, not `--why-budget`. Related: [[plan-exp-step-note-burns-budget]].

Outcome (10-31 08:00): E278 s5's bisect named the arm (wires 0.46 mm from packed stand-ins: 126 open -> 64 without wires, 25 with the gap +1.0 mm) but fixed nothing. Applied the rule: stopped E278 with a lesson that names the arm and its numbers, and opened E279 with ONLY the fix plus the test that never ran (budget 3, with the step-1 gate and the stop line on the same count: <= 5 / > 20 of 126). Never extend a third time.
