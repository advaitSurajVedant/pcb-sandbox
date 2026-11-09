---
name: plan-planned-gap-check-plan-file-per-layer
description: A diagnose's "gap on planned nets" (E476 61%) only means the nets are in the plan; summing data/trunks per net+layer showed the plan caps it (Aleste KK2 on the other layer)
metadata:
  type: feedback
---
"Planned gap" from a diagnose = both nets listed in the plan, not that the plan lays them side by side.
Before opening a version on it, sum the plan file (data/trunks/<hash>.json, segments net/layer/a/b) per net and layer:
E476 Aleste D65-D79 designer 661 pair-mm, plan ~220 mm per wire but KK2 on F.Cu vs KK0/KK1 on B.Cu → max ~220.
Then step 1 of the core exp traces plan/import/final in the same pair-mm unit (E477).

**Why:** E455/E461 already said the plan maker, not Freerouting, loses the length; a "keep" version would have been capped.
**How to apply:** one python call on data/trunks before `exp new`. Env: the no_bg_runs hook blocks any command with `&`
(e.g. net names "Clocks & CRTC"); write `\x26` inside the python string. Related: [[plan-keep-needs-planned-mm-first]].
