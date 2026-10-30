---
name: plan-split-classes-share-cause-fix-the-cause
description: Builder's "fix the largest class" stalled on a near-even contaminated split (E244 s1 WANDER 10 vs SHARE 8, CROSS 0) → merge classes with one mechanism and spec that fix
metadata:
  type: feedback
---
When a Part A class table splits near-even (E244 s1: WANDER 10, SHARE 8, CROSS 0 of 19), the builder's "fix only the
largest class" rule makes it build nothing and burn a step. Read the rows: 6 of WANDER were an earlier bus's pin legs and
SHARE was planned spines overlapping; both = room the planner never charged to the bus that uses it (full width, legs).

**Why:** a class scheme picked before the data can cut one cause into two labels; the "largest" rule then hides it.
**How to apply:** in a spec with a classify-then-fix step, write "fix the largest class, or the cause two classes
share"; in PLAN, merge classes by mechanism (here: footprint = legs + full-width spine in the room map, pcb-cwai).
Related: [[plan-pin-zone-fails-split-leg-vs-spine]], [[plan-alone-vs-sequence-gap-names-part]].
