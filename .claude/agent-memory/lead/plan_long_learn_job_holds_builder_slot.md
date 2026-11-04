---
name: plan-long-learn-job-holds-builder-slot
description: A 3 h learning job (E311 at 10 workers) holds the builder's one gpu-run slot, so the main bet's next routing run cannot start; plan the chain before launching it
metadata:
  type: project
---
11-01 PLAN c010345: E311's 38 big-board layouts at 10 workers take ~3 h and are queued to launch right after the
E313 P8000 pair. With one gpu-run job per role ([[plan-launcher-in-scripts-refused-one-job-per-role]]), the main bet
(and any third experiment) gets no routing run for those 3 h, though the box has ~20 free cores.
**Why:** the main bet must get at least every other builder step; a single long job silently starves it.
**How to apply:** before a long job launches, decide what else needs routing in the next 3 h and put it in the same
launcher (one router/ chain job, worker cap ~12 FR total, [[plan-combined-job-worker-cap-check-load]]). Fill the
waiting builder steps with no-routing diagnose work (E314 bus/not-bus split) that picks the next run.
11-03 PLAN c231350: same case the other way: E329's 1-process 9900 s Aleste run was about to hold the slot while
E331's 16-run via-cost grid waited. Folded both into one router/e331_job.py (E329 arm + grid + auto-picked full runs
inside the 2.8 h); cost: E329 waits one more cycle for the commit; fallback in the prep bead = launch E329 alone.
