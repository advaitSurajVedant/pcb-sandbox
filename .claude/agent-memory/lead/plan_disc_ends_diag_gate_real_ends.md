---
name: plan-disc-ends-diag-gate-real-ends
description: Corridor diagnose GO with free-choice disc ends (E471 6/6) does not prove fixed real fan ends fit; the version's step-1 gate counts free real end points first
metadata:
  type: feedback
---
E471 found band-wide corridors 6/6 but its start/goal were any free cell within 3 mm of pins; E470 died at `end_blocked` from fixed fan ends. E472 step 1 therefore counts the 24 real fan-end points free in the band-inflated grid (taper per-lane where blocked), lays ribbons in sequence as obstacles, and gates on the post-simplify path.
**Why:** a diagnose that chooses its own endpoints sidesteps the exact place the last version failed.
**How to apply:** when a diagnose relaxes a constraint (ends, other routes, simplify), the follow-up version's first gate restores that constraint and reports it as its own column. See [[plan-failure-moves-downstream-measure-existence]].
