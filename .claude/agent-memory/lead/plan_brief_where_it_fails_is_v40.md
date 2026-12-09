---
name: plan-brief-where-it-fails-is-v40
description: The brief's WHERE IT FAILS block shows the written champion (v40), not the working best (v74); targets copied from it are stale
metadata:
  type: feedback
---
Before writing an experiment target or a directive plan from the brief's WHERE IT FAILS numbers, print the per-cause rows of the working-best router's own autopsy (runs/autopsy/fr-keepout@v74-e14-t1..t3 and -q1 /dev-v2-rs2/summary.json).
**Why:** 12-08 E603 and the D012 plan cited "136 of 280 via opens" (v40); on v74 dev it is via 15-18 of ~59, PSLab and ExG 0 via opens. A diagnose was specced on opens that no longer exist; a Fable step went to find it. Also: D012 is about needless vias, not only opens (v74: karabas 90 v 24, srambo 40 v 10, P8000 26 v 2), and the order test finds 0 groups on ExG, so the measure is blind on the owner's named board.
**How to apply:** label every target with the run it comes from (t1-t3 = 3 runs, q1 = 1 run). If both words of a diagnose lead to closed work, re-scope or stop it before the builder claims it. Related: [[plan_byhand_fr_arm_not_pipeline_gate_on_current_rows]].
