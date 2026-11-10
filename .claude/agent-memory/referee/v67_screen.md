---
name: v67 screen
description: pcb-3lrjp E413 v67 relaunched 11-10 14:00 (job e14-v67-r1b-20261110-1400-20261110-135918) after machine reboot killed the 09:06 job
metadata:
  type: project
---
First job (09:06) died exit 137 at reboot, no output. Relaunched 14:00 same plan (runs/referee/pcb-3lrjp), load ~2 at start. Worktree lacks data/neck_walled_pins.json -> spec cp workaround.
NEXT: poll, first-board check, autopsy runs/eval/fr-keepout@v67-e14-c1/dev-v2-rs2, compare v63 c1-c3 (ExG+pwm walled/free, pwm DRC, load; v63 base load differs), lab.py exp verdict E413, evaluated.txt. Then pcb-rrc9k.
