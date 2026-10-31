---
name: own-finisher confirm
description: pcb-an75 launched 10-31 02:50 (job e14-own-finisher-v1-r23-20261031-025024), runs c2+c3 side by side, 8 cpus each; NEXT poll, autopsy both, per-board DRC vs v40, verdict E252 confirm
metadata:
  type: project
---

Plans/specs: runs/referee/pcb-an75/ (make_plans.py, plan-r2/r3.json). Output under runs/wt/e14-own-finisher-v1-r{2,3}/runs/eval. Run 1 used 16 cpus; these use 8 each (as v40 r2 did) - mention in verdict. Launch: tools/gpu-run must be the bare first word (no cd prefix). ~6 h+.
