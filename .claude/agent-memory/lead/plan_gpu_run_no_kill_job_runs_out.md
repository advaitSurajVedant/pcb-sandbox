---
name: plan-gpu-run-no-kill-job-runs-out
description: tools/gpu-run has no kill/cancel and the sandbox can't see the pid, so a failing builder job holds the one slot until it ends (E364 11-04)
metadata:
  type: project
---
gpu-run has no kill option and the job pid isn't visible from the sandbox: a job whose partial read already fails (E364 e364-34: sbs .218->.186 on 18/21 boards) still holds the builder's one job slot until it exits, delaying the next launch (E365).

**Why:** checked 2026-11-04 19:15 (rg kill tools/gpu-run: only liveness checks).

**How to apply:** give 34-board jobs an early-stop gate inside the launcher (e.g. after N boards, stop if the arm trails), or launch small-to-big so a partial read decides early; while a failing job runs, give the builder no-job work (reader fixes, loss-class tallies). Related: [[plan-run-reader-on-partial-rows-at-plan]].
