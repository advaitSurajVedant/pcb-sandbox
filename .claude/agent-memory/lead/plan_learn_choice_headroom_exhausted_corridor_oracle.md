---
name: plan-learn-choice-headroom-exhausted-corridor-oracle
description: Learning which wires to bundle / which plan variant has no headroom (E372 .03, E377 +.02, E378 1396 mm); learn bet moved to corridor oracle through v61 trunks (E381); E220 corridors failed on the old lay
metadata:
  type: project
---
Choice learning is exhausted: E377 pair model .787 vs 2-wire rule .767 (gate +10%), E372 plan-variant oracle .03, E378 pairs outside buses 1396 mm. E373: v61's loss is plan/lay 93% (no trunk 5367 mm, laid short 3988 mm), Freerouting 7%.
**Why:** a learn bet needs an oracle with headroom before any model; E220 (designer corridors on the old lay) failed, but v61 movable trunks are the first lay that gains in Freerouting.
**How to apply:** E381 step 1 = designer-corridor oracle on 4 boards (go: +10% side-by-side mm on 2 of 4, opens not up). If it fails, the learn bet has no choice left with headroom on the current lay: say so in D006's plan and give the slot to core/speed rather than another choice model.
Env: the Bash sandbox refuses `x=$(...)` assignments in a command; run bd create, then list for the id.
