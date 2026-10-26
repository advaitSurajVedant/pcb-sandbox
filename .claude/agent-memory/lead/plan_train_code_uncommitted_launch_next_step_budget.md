---
name: plan-train-code-uncommitted-launch-next-step-budget
description: Builder wrote GPU training code but gpu-run refused it (uncommitted) and made its own p2 launch task → lead raises it to p0, chains read + directive arm after it, extends budget once
metadata:
  type: feedback
---
When a builder step writes new router/ code meant to run as a gpu-run job, the launch can't happen in that step
(gpu-run refuses uncommitted code; the driver commits after the step). The builder then files its own launch task,
often at p2 (E125 pcb-gxwo).

**Why:** the launch is the main thing blocking the learn bet; at p2 it sits behind any p1 task, and the builder logs
two exp-step notes per task, so the budget runs out a step early (E125 hit 4/5 with only data + code done).

**How to apply:** raise the launch task to p0 with Done when = "job heartbeat + id in ONE exp step note"; `bd dep add
<read> <launch>` for the read task and for any directive arm that needs the model (D003 bundle arm pcb-fayo); extend
the budget once (`lab.py exp budget E<n> --add N --why ...`) naming the lost launch step. Next PLAN defers the
blocked tasks to the job's estimated end. In future code-for-a-job specs, put "launch is the next task" in Done when
so the builder isn't surprised. Related: [[plan-launch-script-uncommitted-extend-and-gate-read]].

Recurred E127 (10-26, pcb-crcw): a spec asking "write launcher + dry + gpu-run" in ONE step always fails the last
part; the builder closed the launch task anyway. Since then: any spec that needs new router/ code for a job is TWO
tasks (code+dry, then a p0 launch task whose Done when is "gpu-run --status shows <name> running + read task deferred
ISO"), chained read <- launch <- code. The lead's new launch task: pcb-shox.

Recurred E142 (10-26, pcb-2s03): my spec named the launcher scripts/e142_launch.py; gpu-run refuses anything outside
router/ or eval/, and then refused the router/ copy as uncommitted: 2 refusals, 1 lost step, budget +2. Any launcher
in a spec must be router/<name>.py; check `git log -1 -- <path>` before calling a launch task ready.

Recurred E149 (10-26, pcb-0ams): the launch task itself needed a new arm in router/e143_launch.py, so the builder
coded it in the launch step and gpu-run refused again (1 lost step). A launch task is ready only when every arm it
runs is already in HEAD (rg the arm name in `git show HEAD:router/<launcher>`); else the arm code is the code task.
