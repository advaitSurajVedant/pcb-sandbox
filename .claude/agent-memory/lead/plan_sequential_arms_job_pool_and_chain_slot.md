---
name: plan-sequential-arms-job-pool-and-chain-slot
description: Builder's arms script ran 9 board-arm runs one after another (E199 ~11 h) while a directive's job also needed the one builder slot → ask for a pool, chain launches by bd deps
metadata:
  type: feedback
---
A diagnose arms script ran its 9 board-arm runs one after another (E199: 3 arms x PSLab/120ch/Aleste, 6 s/conn, ~11 h; Aleste 3 x 2.7 h) on a 32-core box, while the owner's newest directive (E200 ribbons, D013) needed the same one builder gpu-run slot.

**Why:** one job per role; an 11 h job holds every other builder launch for half a day, and the arms are independent.

**How to apply:** when a launcher's runs are independent, spec a pool (4, Aleste-sized runs first; pool 3 if load > 24) so the job length = the longest run. Order the slot with a chain: step-1 task -> deferred launch task (defer to the running job's end) -> next launch task, where each launch task defers the next to its own job's end (+Nh, never m). See [[plan-second-referee-job-one-per-role]], [[plan-bd-defer-minutes-parsed-as-months]].
