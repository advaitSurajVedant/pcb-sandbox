---
name: via-spot-screen
description: pcb-9p9d E233 via-spot-v1 screen launched 10-30 05:13; poll, first-board check, autopsy, verdict
metadata:
  type: project
---

pcb-9p9d claimed; job e14-via-spot-v1-r1-20261030-051311 (plan runs/referee/pcb-9p9d/plan.json, make_plan.py there; run via-spot@v1-e14-c1, router 8eaab78f, PCB_E233=1 via `env` in the spec command; record-via-spot-v1-r1.json).
NEXT: within 1 h open first finished board results.jsonl (runs/wt/e14-via-spot-v1-r1/runs/eval/...) for a real output; when done: autopsy, compare with v40 r1/r2 via runs/referee/pcb-s32m/cmp_v58.py, report clean vs 45/46, boards lost, via-cause opens (136 -> <=90), PSLab 27 / 120-channel 25 totals, runtime; `lab.py exp verdict E233`; add "via-spot@v1 e14 <gain>" to scoreboard/evaluated.txt.
Risk: v40 gets 60% of budget so clean boards may be lost.
