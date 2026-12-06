---
name: plan-control-arm-off-base-count-moved
description: Hybrid-layout control arm landed far off its stored base (E584 ExG 46 v 30) -> count parts moved per arm + place in own-layout band before the branch word
metadata:
  type: feedback
---
E584: control arm (re-placed ExG, U1 at our spot) gave 46 opens v 30 for the stored layout; the treatment (U1 near designer) 34. Pre-set branches assumed control ~ base.
**Why:** a re-run placer is a fresh draw; its spread can swamp a one-part effect, so treatment v control means nothing until the control is explained.
**How to apply:** in any hybrid/ablation layout diag, the read bead first counts parts moved per arm v the base layout and places each arm in the board's stored band of own-layout opens; add a CONTROL-OFF-BASE word to the branch map. Better still at design time: build the control by editing the stored layout (no placer re-run). Related [[plan-hybrid-arm-void-check-designer-p0]].
