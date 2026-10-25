---
name: plan-stage-table-find-loss-stage-by-copper-drop
description: When a diagnose read names the losing stage, confirm it from read.json per-stage opens+tracks_mm and run.log (fr_final.violations, legalize.history) — builder said "reroute", data said legalize
metadata:
  type: feedback
---

E092 (10-24): builder handoff said the reroute stage lost the bus nets; read.json's per-stage rows showed opens 70->106 and
tracks_mm 1924->1264 at the **legalize** snapshot (reroute unchanged after it). run.log's one JSON line had
fr_final.violations 351 and legalize.history errors 199/93/29, deleted 189.

**Why:** the stop lesson and the next exp's target must name the right part (8.1); one python print of
board/arm/snap/opens/tracks_mm settles it in one call.

**How to apply:** before stopping a diagnose exp on a stage table, print per-stage opens and copper length per arm; the
stage where copper drops and opens jump is the part. Spec the fix with the stored run dir (core.kicad_pcb, fr-work/board.dsn,
run.log, stages/) as inputs so no new routing run is needed for step 1. See [[plan-core-count-rose-but-handoff-unproven-diagnose-handoff-first]].
