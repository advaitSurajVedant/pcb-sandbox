---
name: plan-prelaid-copper-shifts-cause-to-via
description: Pre-laid copper at pins, FIXED or MOVABLE, failed 4x on karabas-nano (E197 38.3, E200 49, E202 38.7, E216 8.5-core bundles 122-127 vs plain 22; FR ran to the clock) → stop pre-laid starts; plan as FR hints or bundle after route
metadata:
  type: feedback
---
Pre-laid copper next to pins moves opens to another cause instead of removing them, fixed or movable:
- E197 (10-29): straight stubs from all 239 long-row pins, 3 runs vs plain v40: opens 38.3 vs 22.0, wires 16.7 vs 14.7, via 14.7 vs 5.0.
- E200 (10-29): ribbons, 106 wires in 19 designer-matching groups, all legal, FIXED: opens 49 vs 22, wires 23.7, via 16, free 9.3.
- E202 (10-29): same ribbons MOVABLE (DSN route type): Freerouting ripped 18 of 19 groups (1/19 side by side at end) and still ended 38.7 open (wires 16.7, via 12.3, free 9.7). Movable does not rescue it.
- E216 (10-29, 8.5 core = plan-first bundles, 72/87 laid legal): ALL 127/122, TRUNK (rescued wires freed) 122 vs 22; FR used 3706 of 3714 s, pour timed out at 113. Worst yet: even the main bet's core can't go first as copper. Lead peeked autopsy.json in runs/builder/e216/<run>/ before the read (cheap, decisive).
- E201: Freerouting routing bundle nets alone kept 1/19 groups side by side — it won't make ribbons itself.

**Why:** Freerouting treats a start state of ribbons as obstacles or rip-up fodder; it never keeps the shape, and the disturbance costs more than plain routing.

**How to apply:** for a style directive (bundles, ribbons) don't spec another pre-laid-copper variant; use the 8.4 levers Freerouting itself acts on (via cost, per-layer direction), set from the designer's own counts on the board (karabas: designer 555 vias vs our 426, 9922 vs 11007 mm → CHEAPER vias; E143's dearer vias lost 49 vs 33). GO bar always has total opens, shorts, DRC not rising. A single-JSON NO-GO read: lead reads at PLAN and closes the read task. Related: [[plan-two-half-gate-one-half-strong-directive-go]].
