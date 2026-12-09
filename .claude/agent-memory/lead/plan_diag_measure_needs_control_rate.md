---
name: plan-diag-measure-needs-control-rate
description: A diagnose measure that fires on nearly every row (E609 "crossed" 34/40, 26/26) means nothing without the same test on control rows; also read what a column means in the script before wording it
metadata:
  type: feedback
---
A diagnose check that flags almost every row (E609: a wire crosses the needless via's pad-to-pad line on 34/40 srambo, 26/26 P8000, lines up to 38.8 mm) needs a control rate: the same test on rows without the fault (planar nets routed with 0 vias). Without it, no branch (CROSSED/ROOM) can be licensed.
Also: the handoff called the column "nets with vias", but scripts/e609_needless.py set cross_one_layer from the via plan's planar set, not from our route. Check what the column means in the code before writing it for the owner.

**Why:** the stored check for E609 had CROSSED/ROOM/MIXED and no control. The advisor caught it before I specified a finer split of the crossers (12-09 15:10).
**How to apply:** every diagnose bead lists a control column and a NO-SIGNAL word (control rate within 15 points of the fault rate). Before a follow-up bead, run one quick count on the stored json (pad layers, distance bands, crosser class).
Related: [[plan-summary-measure-blind-per-net]], [[plan-diag-word-count-check-table]]
