---
name: plan-stage-column-blind-check-control-rows
description: A stage-split table blamed "unjoined at import" though that column read 000 for every lane, joined control lanes too (E296); check control rows differ before naming a stage
metadata:
  type: feedback
---
Before accepting a stage blame from a per-stage split table, check that the control rows (the ones that end fine) read differently at that stage.
**Why:** E296 split.md: the 02/03 columns read 000 for all 63 lanes, including the 36 joined pad to pad at 08. The builder still labelled 24 opens "unjoined at import". The real evidence was the FR-output column (fr:000/010/100 on open lanes, 111 on joined ones).
**How to apply:** at PLAN, look at a few control rows next to the open rows. A column that reads the same for both is blind: say so in the lesson and name the cause from a column that does separate them. Related: [[plan-stage-blame-check-opens-at-prior-snapshot]].
