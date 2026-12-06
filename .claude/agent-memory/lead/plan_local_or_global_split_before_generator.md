---
name: plan-local-or-global-split-before-generator
description: Placement gap with no single culprit (E584-E586) → split big-part floorplan v small-part fill with a pinned-big-parts arm before choosing a new layout generator (E587)
metadata:
  type: project
---
After single-culprit placement tests all fail (E584 rotation, E585 rule, E586 crossings), do not pick a new layout generator by guess: first split the loss into big parts (floorplan) v small parts (fill). E589: big parts (>8 signal pads) pinned at the designer's poses v pinned at OUR poses (the control; E587 withdrawn for lacking it: pinning alone cost 16 on ExG in E584), plus all-free, same job, 3 settings each, medians.
**Why:** the candidate builds (floorplan search judged by short routes v groups-first fill from the schematic) attack different halves; bobc's suspects sit 4-59 mm off (position never tested), 120ch's sit 0-2 mm off. The placer has no seed (16 "draws" = margin settings) and never reads the schematic. Proxies (HPWL -0.05, RUDY, crossings 0.36) do not predict opens; only real routing does (E588 checks early opens).
**How to apply:** gate on same-job arms, never stored numbers (ExG own band 28-46); launcher in router/ not scripts/; fix both branches as builds in the check so the diag is not filler. Related: [[plan-control-arm-off-base-count-moved]], [[plan-hybrid-arm-void-check-designer-p0]].
