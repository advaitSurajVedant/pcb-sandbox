---
name: plan-stage-table-from-autopsy-before-finishing-target
description: Before picking a finishing target, tabulate per-stage opens from autopsy JSON 'stages' (free, no builder step); v71 ExG 0 at import -> 21 at legalize
metadata:
  type: feedback
---
Each autopsy board JSON has `stages` (opens after import, legalize, ... own_f). A 15-line python file
(runs/lead/v71_stage_table.py; shell loops/braces are refused by the sandbox, so write a file) splits opens
into "router never laid it" vs "our legality step deleted it". v71: ExG import 0 -> legalize 21 -> final 11;
Aleste 52 -> 69; karabas/PSLab/120-ch never laid.
**Why:** after the core line ended (11-15) I almost spent a builder diagnose on what the JSON already showed.
**How to apply:** at a PLAN that opens a finishing target, run the stage table first; legalize-born opens
→ rule-mismatch bug hunt (E554, bugfix exempt from FR freeze); never-laid → order/blocker work.
Also: marking a directive done when its last carrier stops keeps it from being parked (D008, 11-15).
