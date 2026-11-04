---
name: plan-learn-target-autopsy-blockers-not-whole-board
description: After 5 lay-side learn oracles failed (E357 ranker .23 vs .60), learn bet moved to a Freerouting-side use scoped by autopsy blockers (E358) using the existing PCB_LAYER_PLAN_FILE switch
metadata:
  type: project
---
E357 (11-04) closed: designer via-row site unlearnable from local room (MLP held-out .23, rules .12-.17, oracle .79). E358 opened: hold only the nets the v57 autopsy lists as `blockers` of wires opens (list[].blockers in runs/autopsy/<run>/dev-v2-rs2/<board>.json) to the designer's majority layer; E145's model (0.82 bal acc) stands in only if the oracle passes.
**Why:** E145's hard hold of every one-layer net walled others in; scoping by the autopsy's blocker list keeps the hold small and the label tied to what the board needs. PCB_LAYER_PLAN_FILE (router/fr_keepout/__main__.py ~679) already exists, so step 1 needs no new router code.
**How to apply:** at the read, compare against v57 c1-c3 medians (P8000 14, PSLab 11, karabas 10; wires 13/9/9); if fail, the lesson says whether held nets walled others (opens up) or blockers just moved (wires same). Related: [[plan-oracle-gate-twice-final-bar]].
