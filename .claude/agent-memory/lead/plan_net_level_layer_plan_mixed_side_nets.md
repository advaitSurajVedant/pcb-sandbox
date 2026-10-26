---
name: plan-net-level-layer-plan-mixed-side-nets
description: PLAN when a per-net layer plan (DSN use_layer) can't carry the owner's example board because its bundle nets have pads on both sides; also check the dry ran the dev suite's board revision
metadata:
  type: project
---
E142 s1 (2026-10-26): Freerouting 2.4.1 honours per-net `use_layer` class rules, but ExG's bundle nets (U1-P22, U1-U6) reach SMD pads on F.Cu and B.Cu, so 0 nets plannable there; karabas-nano got 56 enforced. Builder offered (a) pre-lay per connection or (b) restrict only where it works.

**Why:** (a) is E136's pre-laid plan again (walled karabas in, 40->139). The owner's example then belongs to the other D012 experiment (E143: planes closed to signals, via cost), whose habit ExG actually breaks (23 vias + 182 mm inner vs designer 10, outer only).
**How to apply:** pick (b), split code / launch / read tasks with a pre-ruled read on the one board the plan applies to; route the example board to the experiment whose lever fits it. Check the dry used the suite's revision (builder used karabas revA; dev-v2 has revB). Extend a 2-step settings exp to 3 up front when its arms need gpu-run (code, launch, read). Related: [[plan-split-result-one-board-wins-one-breaks-diagnose-handoff]].
