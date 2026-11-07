---
name: plan-split-write-launch-create-launch-bead-too
description: When a bead says "launch next step", create the launch bead in the same PLAN (dep on the write bead), else the builder slot idles a cycle
metadata:
  type: feedback
---
pcb-xe4ua (E365+E369, 11-04) wrote the launcher and closed with "launch next step", but no launch bead existed, so nothing ran
for a whole cycle while the builder slot was free (found at PLAN 11-05 00:01; pcb-fe1yy then created).
**Why:** builders only take ready beads; "next step" in a close reason is not a task.
**How to apply:** whenever a spec splits write and launch (see [[plan-referee-slot-booked-use-builder-slot-launch-task]]),
create both beads at once: `bd dep add <launch> <write>`, check `bd ready`. Give the launch bead extra no-job work
(gate reader on partial rows) so the step is not empty.

Recurred 11-07 (E408 s2 pcb-c3f5z): I spec'd write + launch in ONE step; gpu-run refuses uncommitted router/ code and
the driver commits only at step end, so the launch slipped a step and the exp ran over budget (3 -> 5).
**Rule:** new router/ launcher code and its gpu-run launch are always two builder steps; budget them both up front.
