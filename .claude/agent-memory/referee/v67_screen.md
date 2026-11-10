---
name: v67 screen
description: pcb-3lrjp E413 v67 launched 11-10 09:06 (job e14-v67-r1-20261110-090637); data file copy workaround
metadata:
  type: project
---
Plan runs/referee/pcb-3lrjp (mk.py). Worktree lacks data/neck_walled_pins.json (release commit older) -> spec command does sh -c cp from main tree before env. Load 86 at start.
NEXT: check first boards ExG/pwm log shows neck applied, poll, autopsy runs/eval/fr-keepout@v67-e14-c1/dev-v2-rs2, compare v63 c1-c3 (walled/free on ExG+pwm, pwm DRC, load), `lab.py exp verdict E413`, evaluated.txt line. Then pcb-rrc9k.
