---
name: plan-gpurun-needs-committed-code
description: A builder fix + relaunch in one step fails because gpu-run refuses uncommitted code (exit 65); the launch lands next step; also exp new refused even as bare call (x4 12-09)
metadata:
  type: project
---
gpu-run refuses code not yet committed (exit 65); the driver commits only after the step. So a fix-and-relaunch in one builder step always slips the launch to the next step (E604, 12-09).
**Why:** I wrote "relaunched first this cycle" in STATUS on 12-09 04:55; it had not run.
**How to apply:** a bead that edits launcher code says "launch = first act of the NEXT step"; never write "running" in STATUS before `gpu-run --status` shows it and rows exist. Count the launch as the tail of the edit step if budget is spent. Also: lab.py exp new refused x4 on 12-09 even as bare call without `cd &&` (that wasn't the cause); don't carry a main-bet run under an unrelated open exp (no registered check). See [[plan-lab-permission-partial]], [[plan-launch-reported-but-died-at-import]].
