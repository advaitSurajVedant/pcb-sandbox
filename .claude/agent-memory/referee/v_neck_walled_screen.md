---
name: neck-walled screen
description: pcb-41i0 launched 10-30 11:06 (job e14-neck-walled-v1-r1-20261030-110557); NEXT poll, autopsy, verdict E231
metadata:
  type: project
---

Run neck-walled@v1-e14-c1 on dev-v2-rs2, router commit 8eaab78f, spec has PCB_NECK_WALLED=1 PCB_E190=1. Plan: runs/referee/pcb-41i0/make_plan.py (copy of the via-spot one, reuse cmp.py/ap.py in runs/referee/pcb-9p9d).
Judge: walled opens ExG + pwm-2420-lus 13 -> <=4, no clean board lost vs v40 (46), no new DRC types.
gpu-run must be its own bare Bash call.
- 10-30 15:15 poll: running, ~14 of 56 boards done (output in runs/wt/e14-neck-walled-v1-r1/runs/eval/, copied to runs/eval only at end); empty out.log is normal
- 10-30 15:38 poll: still running, ~26 boards of 56; est. done ~17:00
- 10-30 16:23 poll: running, ~31 of 56 boards
- 10-30 16:36 poll: running
- 10-30 17:15 poll: running
- 10-30 17:30 poll: running, ~34 of 56 boards (PSLab in progress)
- 10-30 17:35 poll: running, ~37 of 56 boards
- 10-30 17:38 poll: running, still going
- 10-30 17:41 poll: running, ~40+ of 56 boards
- 10-30 17:45 poll: running, ~50 of 56 boards; pcb-gqrf (E252 own-finisher-v1, needs PCB_OWN_FINISHER=1) waits for this job to end
- 10-30 17:48 poll: running, job heartbeat live
- 10-30 17:50 poll: running, heartbeat live
- 10-30 17:54 poll: running, heartbeat live
- 10-30 17:57 poll: running, 51 of 56 boards
- 10-30 17:59 poll: running, 51 of 56 boards
- 10-30 18:01 poll: running (heartbeat live)
- 10-30 18:11 poll: running (heartbeat live)
- 10-30 18:14 poll: running (heartbeat live)
- 10-30 18:21 poll: running, ~53 of 56 boards
- 10-30 18:26 poll: running (heartbeat live)
