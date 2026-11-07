---
name: v64 screen
description: pcb-b9osd E396 v64 screen launched 11-07 11:37; v63 E380 closed gain same day
metadata:
  type: project
---

pcb-n1jhh CLOSED 11-07: E380 gain (v63 clean 46/46/46 = v57, Aleste median opens 34 vs 43, side-by-side 21.5k mm); evaluated.txt has fr-keepout-v63 e14 gain.
pcb-b9osd launched 11-07 11:37 (job e14-v64-r123-20261107-113733, router pin ecc5ca30, plan runs/referee/pcb-b9osd/plan.json).
NEXT: poll, check log for PCB_E394 env, autopsy 3 runs, compare with v57 and v63 using runs/referee/pcb-n1jhh/{cmp,ak}.py + bund.sh (swap names), verdict E396, evaluated line.
**Why/How:** Bash refuses `$var`, pipes after gpu-run, brace+quote in one-liners: write scripts to files, run gpu-run bare. Autopsy per-board JSON has `opens` (int), `classes`, `vias`.
