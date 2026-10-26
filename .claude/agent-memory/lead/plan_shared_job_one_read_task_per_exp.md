---
name: plan-shared-job-one-read-task-per-exp
description: When one builder job carries arms of several experiments, each experiment needs its own pre-ruled read task chained on the launch; check with bd list after folding arms in
metadata:
  type: feedback
---

When a launch task gathers arms of several experiments (pcb-dsza 2026-10-26: E143 + E145 + E140), make one read task per experiment, each `bd dep add <read> <launch>`, deferred to the job's end, with its own pre-ruled check. Folding arms in over several PLANs left only E140's read (o30r); E143 and E145 had none until PLAN c100337 added pcb-06oa and pcb-fmes.

**Why:** a read that doesn't exist never runs; the experiment stalls after its job ends and its step budget sits idle.

**How to apply:** each PLAN, `bd list --status open,in_progress,deferred,blocked` and check every experiment with arms in a pending job has a read task; if a read depends on another exp's result (E145 "beats E142's plan"), add that dep too. Tell the arms task to re-defer all reads to the job's estimated end at launch. See [[plan-gpu-run-one-job-per-role-queue]].
