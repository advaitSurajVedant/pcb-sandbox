---
name: plan-split-result-one-board-wins-one-breaks-diagnose-handoff
description: PLAN when a main-bet whole-router run wins big on one board and breaks another (E136 PSLab 62->20, karabas 40->139) and the rule needs both → stop, diagnose the hand-off on the broken board with pre-ruled arms
metadata:
  type: feedback
---
When the main bet's whole-router test wins on one board and collapses on the other (E136: PSLab 62->20 open, karabas-nano
40->139 because Freerouting after the plan ended at 204 unrouted, 315 violations, clock cut to 584 s) and the pre-ruled
GO needs both: stop it (lead may read the ended job itself; close read + score tasks), then open a 2-step diagnose on the
broken board's hand-off with arms that each point at one fix (A = full FR clock, B = drop DRC-bad plan copper), PSLab as
control; each arm's outcome pre-rules the next main bet.

Also: own re-lay engines failed 3x (E132/E134/E137 ≤16% put back) → next re-lay engine = Freerouting itself with all other
wires fixed (E139); v40's reroute stage only reruns FR whole-board with keep-outs, it never lifts a net set.

**Why:** a big single-board gain is the strongest signal in many cycles; a plain stop would lose it, a version would lose on
the suite.
**How to apply:** read gpu-run --status before honouring a read task's defer; use two runs/lead scripts (lab, then bd) run once.
