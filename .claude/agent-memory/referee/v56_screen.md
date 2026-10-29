---
name: v56-screen
description: pcb-zxzs E203 v56 screen launched 10-29 09:27; poll, first-board check, autopsy, verdict
metadata:
  type: project
---

pcb-zxzs claimed; job e14-v56-r1-20261029-0930-20261029-092720 (plan runs/referee/pcb-zxzs/plan-v56-r1.json, router c59c6b8d, run name fr-keepout@v56-e14-c1).
NEXT: within 1 h open first finished board (output board present, real tiers) else kill + verdict broken; then autopsy, compare v40 r1/r2 (cmp_e190.py in pcb-yau8 as model), watch beast-phat/deskbot/flypi, verdict E203.
Lesson: gpu-run must be bare (no pipe/tail, no $(date)).
