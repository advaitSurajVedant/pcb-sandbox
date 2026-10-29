---
name: plan-hybrid-drops-failed-part-add-fallback
description: Hybrid router (E214 ribbon trunk + guided ends) dropped wires whose trunk failed instead of handing them to the other router; knobs on the failing part (trunks-first, far starts, short retry) all laid fewer
metadata:
  type: feedback
---
When a hybrid of two routers loses wires at one part (E214: ribbon trunk fails 17/87 karabas, 37/57 P8000), first check whether failed wires get the OTHER router as a fallback. In E214 they were simply dropped; 3 knob arms on the trunk (s2) all laid fewer (49-51 vs 59).

**Why:** the single-wire search alone (E213) laid 74/87 and 21/57, more than the hybrid; a hybrid without fallback can only lose against its better half.

**How to apply:** spec the fallback (split failed group, then single-wire router) before more knobs; bar = at least the better half's count (E214 s3 pcb-u84s). Related: [[plan-failed-stage-swap-in-proven-layer]].
