---
name: own-finisher screen
description: pcb-gqrf launched 10-30 18:47 (job e14-own-finisher-v1-r1-20261030-184738); NEXT first-board check, autopsy, verdict E252
metadata:
  type: project
---

Run own-finisher@v1-e14-c1 on dev-v2-rs2, router dd20445b, spec = v40 command + `env PCB_OWN_FINISHER=1` (no E190). Plan: runs/referee/pcb-gqrf/make_plan.py; reuse cmp.py/ap.py from runs/referee/pcb-41i0.
Judge: opens 280 -> <=180 or clean >=46; 0 new shorts/DRC; clean boards lost 0. Void (not NO-GO) if no 'own_finisher:' lines in err.log of an unclean board (check PSLab). Report opens by cause vs v40 e14-c2.
Job is ~6 h like the others (output in runs/wt/e14-own-finisher-v1-r1/runs/eval until end).
