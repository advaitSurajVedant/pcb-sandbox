---
name: plan-parallel-builder-run-cap-while-referee-scores
description: Builder's parallel fast loop defaults to cores//3 boards at once (9 on 32 cores); launching it while a time-budgeted Referee job runs can skew the Referee's scores → spec a --jobs cap and a load ceiling
metadata:
  type: feedback
---
When a builder step launches a many-boards-at-once run (E210 fastloop: min(boards, cores//3, GB//4) = 9 on this 32-core PC) while the Referee's scoring job runs, spec a cap (--jobs 5) and a load ceiling (uptime under ~24 of 32).

**Why:** board budgets are time-based; extra load changes what Freerouting finishes in time, so a Referee result can shift (E194 load already voided a builder check; see [[plan-relaunch-died-stale-worktree-load-split]] in the older index).

**How to apply:** check `tools/gpu-run --status` for a running Referee job before speccing any parallel builder run; write the cap and the uptime check into the bead notes; say "skip launch if a builder job runs" (1 gpu-run job per role).
