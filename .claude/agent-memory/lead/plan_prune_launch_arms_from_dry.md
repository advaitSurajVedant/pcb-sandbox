---
name: plan-prune-launch-arms-from-dry
description: Before a full-budget launch, prune arms with the dry trial's numbers - drop arms worse on both measures, swap an extreme setting for a milder one
metadata:
  type: feedback
---
Before a full-clock launch, use the short dry trial to pick its arms: drop an arm that is worse on both measures
(E143 dir10 on ExG: 128 vias and 49 open vs off 92/29), and swap an extreme setting that wins one measure but loses
badly on the other for a milder value (via300: 21 vias but 77 open -> a mild via cost).
**Why:** the job tool runs one builder job at a time, so each wasted arm delays the owner's tests; completion ranks
above vias, so a setting that opens many connections can't win.
**How to apply:** write the chosen arms and the order into the launch task's notes with --append-notes (not --notes),
and keep the pre-ruled read. Short dries are informational (60 s left Freerouting no time on ExG; 110 s worked).
Related: [[plan-gpu-run-one-job-per-role-queue]].
