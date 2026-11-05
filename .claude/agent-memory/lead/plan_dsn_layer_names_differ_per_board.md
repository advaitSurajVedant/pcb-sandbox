---
name: plan-dsn-layer-names-differ-per-board
description: A per-layer rule handed to Freerouting (use_layer) was silently ignored because DSN layer names differ per board and later p2 DSNs dropped it (E362 s1, 11-04)
metadata:
  type: project
---
E358/E361 judged the designer-layer hold 3 times; E362 step 1 found the rule never applied: use_layer said F.Cu/B.Cu, but P8000's DSN layers are Front/Back and PSLab's F.Cu-L1 style; and every p2-*.dsn (PCB_E190 pass, retries) had no use_layer at all.
**Why:** "use_layer is in every DSN" was checked by grep for the keyword, not for a layer name that exists in that DSN, and only on board.dsn.
**How to apply:** any spec that hands a per-layer or per-net rule to Freerouting: done-when = per net, a rule line whose layer name is in that DSN's (structure (layer ...)), in board.dsn AND every p2-*.dsn. See [[plan-hold-handoff-never-checked]].
